
from src.file_ingestion import read_files
import config.settings as settings

def main():

    inbound_file_path = settings.INPUT_DIR
    read_files(inbound_file_path)

if __name__ == "__main__":
    main()


