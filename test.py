
from google.api_core.client_options import ClientOptions
from google.cloud import documentai

PROJECT_ID = "project-27f43cfc-357d-4f65-8af"
LOCATION = "us"
PROCESSOR_ID = "f355606be3a6927d"

try:
    client = documentai.DocumentProcessorServiceClient(
        client_options=ClientOptions(
            api_endpoint="us-documentai.googleapis.com"
        )
    )

    processor_name = client.processor_path(
        PROJECT_ID,
        LOCATION,
        PROCESSOR_ID
    )

    processor = client.get_processor(name=processor_name)

    print("\n✅ DOCUMENT AI IS WORKING!")
    print("Processor name:", processor.display_name)
    print("Processor type:", processor.type_)
    print("Processor state:", processor.state)

except Exception as e:
    print("\n❌ DOCUMENT AI TEST FAILED")
    print("Error:", str(e))
