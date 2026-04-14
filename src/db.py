"""
Database connection functions

@author: Felix Teutloff
@date: 04-2026
@version: 0.1
"""
import pymongo as pym
from pandas import DataFrame


class database_connection():
    def __init__(self, uri):
        """
        Opens a connection to the database.

        Parameters:
        -----------

            uri: String; The Uniform Resource Identifier for the DB to connect
                to.
        """

        client = pym.MongoClient(uri)
        self.__collection = client.galactic_plane_catalogue.candidate_data

    def find(self, constraint: dict) -> DataFrame:
        """
        Query the database with constraints.

        Parameters:
        -----------

            constraint: dict; Query constraints in the form of a dictionary.
            Need to be in a format MondDB understands.

        Returns:
        --------

            df; DataFrame; Pandas dataframe of found contents.
        """
        return DataFrame(self.__collection.find(constraint))

    def aggregate(self, pipeline: list[dict]) -> DataFrame:
        """
        'Advanced' Query with aggregation.

        Parameters:
        -----------

            pipeline: list[dict]; A pipeline for the db query to execute.
            Need to be in a format MondDB understands.

        Returns:
        --------

            df; DataFrame; Pandas dataframe of found contents.
        """
        return DataFrame(self.__collection.aggregate(pipeline))


def establish_default_connection():
    """
    Establishes a connection to my default database.
    """
    return database_connection("mongodb://localhost:37017")
