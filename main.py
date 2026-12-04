
from src.file_ingestion import read_files, archive_files
import config.settings as settings

def main():

    inbound_file_path = settings.INPUT_DIR
    files = read_files(inbound_file_path)[1]

    archive_path = settings.ARCHIVE_DIR

    if files != []:
        archived = archive_files(files, archive_path)

if __name__ == "__main__":
    main()


