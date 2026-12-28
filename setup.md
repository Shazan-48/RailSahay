# Pre Setup
Please change the directory to RailSahay folder(if it's not)
# Automatic Setup
To setup the project properly in your machine, two setup files are provided in the RailSahay directory viz, `setup.sh` `setup.bat`<br><br>
`setup.sh` It can be used by Linux users (Arch, Ubuntu, Fedora) and macOS users too.<br>
`setup.bat` It can be used by Windows users.<br><br>
Run `setup.sh` in terminal with cmd, <br> `bash setup.sh` <br> It will setup everything for you ;)
<br>
# Manual Setup (If Setup Scripts Fail)

If setup.sh or setup.bat fails to execute, you can manually configure the project by following the instructions below.

1. Create a Virtual Environment

Windows (Command Prompt / PowerShell):
`python -m venv venv`

Linux / macOS (Terminal):
`python3 -m venv venv`

2. Activate the Virtual Environment

Windows (Command Prompt):
`venv\Scripts\activate`

Windows (PowerShell):
`.\venv\Scripts\Activate.ps1`

Linux / macOS:
`source venv/bin/activate`

3. Install Required Dependencies

After activating the virtual environment, install the dependencies listed in requirements.txt.

Windows / Linux / macOS:
`pip install -r requirements.txt`

4. Verify Installation

To verify that the dependencies have been installed successfully:

`pip list`

5. Run the Project

Once all dependencies are installed, start the application:

`python app.py`
<br>

# Database Setup

RailSahay uses SQLite3 as its database management system.

The `db_setup.py` file is provided to automatically create the railsahay.db database file along with all the required tables and database schema needed for the project.
<br> Automatic setup file `setup.sh` does this step for you, in case of failure do follow the manual steps below,

To initialize the database, run:

`python db_setup.py`

This script will:

    Create the railsahay.db SQLite database file.
    Generate all the required database tables.
    Set up the necessary primary keys and foreign key relationships.
    Initialize the database schema required by RailSahay.

# Running the Project
<br>

`python app.py`

<br>Important Notes:

Make sure Python is installed on your machine before starting the setup.
Windows users can use py instead of python if the latter is not recognized.
Linux/macOS users can use python3 instead of python.
Always activate the virtual environment before installing dependencies or running the application.
If PowerShell blocks script execution, you may need to adjust its execution policy for the current session.

Your RailSahay project is now ready to run!
