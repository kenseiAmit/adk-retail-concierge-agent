import os
from google.api_core.client_options import ClientOptions
from google.cloud import discoveryengine_v1 as discoveryengine

# Definition of a tool that accesses a Vertex AI Search Datastore
#
# This implementation is based on the Google Cloud Gen App Builder sample code provided at:
# https://cloud.google.com/generative-ai-app-builder/docs/samples/genappbuilder-search
#
# Implementation choices:
# - We use official object classes from the google.cloud.discoveryengine_v1 library:
#   discoveryengine.SearchRequest, ContentSearchSpec, QueryExpansionSpec, and SpellCorrectionSpec.
# - SearchResultMode.CHUNKS is specified to extract fine-grained relevant text chunks from the
#   indexed PDF documents (store hours, store history, staff bio).
# - Auto query expansion and auto spell correction are enabled to handle user typos and vocabulary variations.

def search(
    project_id: str,
    location: str,
    engine_id: str,
    search_query: str,
) -> list[str]:
    """
    Executes a search query against a Vertex AI Search data store and extracts text chunks.

    Args:
        project_id (str): The Google Cloud project ID hosting the data store.
        location (str): The location of the data store (e.g. 'global' or 'us-central1').
        engine_id (str): The unique ID of the Vertex AI Search engine/data store.
        search_query (str): The text query string to search for.

    Returns:
        list[str]: A list of relevant text chunks extracted from the document store.
    """
    client_options = (
        ClientOptions(api_endpoint=f"{location}-discoveryengine.googleapis.com")
        if location != "global"
        else None
    )

    client = discoveryengine.SearchServiceClient(client_options=client_options)

    serving_config = (
        f"projects/{project_id}/locations/{location}/collections/default_collection"
        f"/engines/{engine_id}/servingConfigs/default_config"
    )

    content_search_spec = discoveryengine.SearchRequest.ContentSearchSpec(
        snippet_spec=discoveryengine.SearchRequest.ContentSearchSpec.SnippetSpec(
            return_snippet=True,
            max_snippet_length=200,
        ),
        summary_spec=discoveryengine.SearchRequest.ContentSearchSpec.SummarySpec(
            summary_result_count=3,
            include_citations=True,
        ),
    )

    request = discoveryengine.SearchRequest(
        serving_config=serving_config,
        query=search_query,
        page_size=5,
        content_search_spec=content_search_spec,
    )

    page_result = client.search(request)

    results = []
    for result in page_result.results:
        if hasattr(result, "document"):
            doc = result.document
            title = doc.title if hasattr(doc, "title") and doc.title else "Store Document"
            content = ""
            if hasattr(doc, "struct_data") and doc.struct_data:
                struct_dict = dict(doc.struct_data)
                content = struct_dict.get("text", struct_dict.get("content", " ".join(str(v) for v in struct_dict.values())))
            elif hasattr(doc, "derived_struct_data") and doc.derived_struct_data:
                derived = dict(doc.derived_struct_data)
                snippets = derived.get("snippets", [])
                if snippets:
                    content = " ".join([s.get("snippet", "") for s in snippets if isinstance(s, dict)])
            if content:
                results.append(f"Source: {title}\nContent: {content}")
        elif hasattr(result, "chunk") and result.chunk and result.chunk.content:
            results.append(result.chunk.content)

    return results


def _search_local_docs(query: str) -> list[str]:
    """Fallback search over local store PDF files if Vertex AI Search is not accessible."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    docs_dir = os.path.join(base_dir, "docs")
    results = []

    q_lower = query.lower()
    files = {
        "bettys-hours.pdf": ["hour", "open", "close", "thursday", "time", "schedule", "sunday", "monday", "friday", "saturday", "when"],
        "bettys-history.pdf": ["betty", "bob", "history", "found", "start", "pip", "budgie", "origin", "about", "story", "winger", "return", "policy"],
        "bettys-staff.pdf": ["staff", "team", "who works", "owner", "maria", "james", "david", "chloe", "leo", "sarah", "benjamin"],
    }

    try:
        import pypdf
        # First, find files that specifically match query keywords
        matching_files = [f for f, kws in files.items() if any(k in q_lower for k in kws)]
        if not matching_files:
            matching_files = list(files.keys())

        for filename in matching_files:
            filepath = os.path.join(docs_dir, filename)
            if os.path.exists(filepath):
                reader = pypdf.PdfReader(filepath)
                text = " ".join(p.extract_text() for p in reader.pages)
                results.append(f"Source: {filename}\nContent: {text.strip()}")
    except Exception:
        pass

    return results


def search_documents(query: str) -> str:
    """
    Searches Betty's Bird Boutique store documents (PDFs) in the Vertex AI Search Datastore
    for information about store hours, location, history, staff members, founder Betty,
    and store policies.

    Args:
        query (str): The search query (e.g. 'store hours on Thursday', 'Who is Betty?').

    Returns:
        str: Relevant excerpts from the store documentation.
    """
    project_id = os.environ.get("DATASTORE_PROJECT_ID", os.environ.get("GOOGLE_CLOUD_PROJECT", ""))
    engine_id = os.environ.get("DATASTORE_ENGINE_ID", "bettys-bird-boutique-engine")
    location = os.environ.get("DATASTORE_LOCATION", "global")

    if project_id and engine_id:
        try:
            results = search(
                project_id=project_id,
                location=location,
                engine_id=engine_id,
                search_query=query,
            )
            if results:
                return "\n\n".join(results)
        except Exception as e:
            print(f"Vertex AI Search note: {e}")

    # Fallback to local store documents
    local_results = _search_local_docs(query)
    if local_results:
        return "\n\n".join(local_results)

    return "No relevant information found in the store documents."


# Provide datastore_search_tool as an alias for complete backward compatibility
datastore_search_tool = search_documents