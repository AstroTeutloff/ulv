"""
Dash application for plotting df data

@author: Felix Teutloff
@date: 04-2026
@version: 0.1
"""
from astropy.coordinates import SkyCoord
import astropy.units as u
import numpy as np
import db
import app
from cliargs import parse_and_unpack
import pandas as pd

db_connection = db.establish_default_connection()
if isinstance(unpacked := parse_and_unpack(), list):
    # Load the dataframe
    df = db_connection.aggregate(unpacked)
else:
    df = db_connection.find(unpacked)

id_col = "Gaia_DR3_Source_ID"

c = SkyCoord(df.ra, df.dec, unit=(u.degree, u.degree))
df['gal_lon'] = c.galactic.l.wrap_at(180*u.deg).value
df['gal_lat'] = c.galactic.b.value
# print(df.columns)
# df["sqpoints"] = df.npoints.apply(np.sqrt)
# df["norm"] = df.variability * df.sqpoints
# id_col = "g"

# Load the application
application = app.create_app(df, id_col)

if __name__ == "__main__":
    # Run the application
    application.run(debug=False, port=5000)
