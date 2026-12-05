'''
from src.file_ingestion import read_files, archive_files
import config.settings as settings
from src.transformer import apply_transformation
from src.validators import validate_and_split
from src.writer import write_output

def main():

    inbound_file_path = settings.INPUT_DIR
    outbound_file_path = settings.OUTPUT_DIR
    df, files = read_files(inbound_file_path)
    #df = read_files(inbound_file_path)[0]

    archive_path = settings.ARCHIVE_DIR

    if files != []:
        archived = archive_files(files, archive_path)

        transformed_df = apply_transformation(df)
        print (transformed_df.head())

        successful_df, unsuccessful_df = validate_and_split(transformed_df)

        print(successful_df.head())
        print(unsuccessful_df.head())

        write_output(successful_df, unsuccessful_df, outbound_file_path)


if __name__ == "__main__":
    # dag.test()
    main()
'''





