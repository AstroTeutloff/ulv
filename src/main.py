"""
Dash application for plotting df data

@author: Felix Teutloff
@date: 04-2026
@version: 0.1
"""
import db
import app


# Load the dataframe
df = db.establish_default_connection().aggregate([])

# Load the application
application = app.create_app(df, "Gaia_DR3_Source_ID")

if __name__ == "__main__":
    # Run the application
    application.run(debug=False, port=5000)
