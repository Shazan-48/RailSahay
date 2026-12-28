# RailSahay – Railway Assistance & Lost Property Recovery Platform
### Project Overview

RailSahay is a Flask-based Railway Assistance Platform developed to make the process of reporting and recovering lost belongings during train journeys more organized and efficient.

The platform connects three types of users: Passengers, RPF Officers, and Station Administrators, providing a centralized system where passengers can report missing belongings and railway personnel can coordinate the recovery process.

Rather than functioning as just another lost-and-found listing website, RailSahay focuses on train tracking, station-based officer assignment, recovery coordination, and passenger communication.

Live Project: https://shazaan.pythonanywhere.com

### Features
Passenger registration and account management.
Lost-property reporting with detailed train and journey information.
Train information retrieval using Selenium and NTES.
Next-station prediction based on available platform information.
Automatic report assignment to the least-busy eligible active RPF Officer.
Separate dashboards for Passengers, RPF Officers, and Administrators.
Officer workload and availability management.
Report status tracking and recovery coordination.
Email notifications regarding successful item recovery.
OTP-based email functionality for password recovery.
Manual next-station entry as a fallback when automatic train tracking fails.
### Technology Stack
Component	Technology
Backend	Python, Flask
Frontend	HTML, CSS, JavaScript
Templating Engine	Jinja2
Database	SQLite3
Browser Automation	Selenium
Railway Information	National Train Enquiry System (NTES)
Email Functionality	SMTP / OTP-based email
### User Roles

RailSahay provides role-based access for three categories of users.

#### 1. Passenger

Passengers are the primary users of the platform.

Register their own accounts through the application.
Submit reports containing details about missing belongings.
Provide train number, journey date, coach and seat information.
Track the progress of submitted reports.
Receive email notifications regarding the recovery of their belongings. <br>
#### 2. RPF Officer

RPF Officers are responsible for handling assigned lost-property reports.

Access their assigned reports.
View passenger-provided information.
Investigate reported missing belongings.
Update the progress and recovery status of assigned reports.
Notify administrators when an item is successfully recovered. <br>
#### 3. Station Administrator

Administrators coordinate the overall recovery process at their respective stations.

Manage RPF Officer accounts.
Monitor submitted and assigned reports.
Track officer workload and availability.
Review recovery updates submitted by officers.
Verify successful recovery and close reports.
Application Workflow

### Working

A passenger logs in and submits a report containing details about their missing belongings and train journey.
Train Information Retrieval: The system uses Selenium to access NTES and retrieve the train's station and platform information.
Next Station Prediction: Based on the retrieved information, the system identifies the likely next stoppage of the train.
Officer Assignment: The report is assigned to the least-busy eligible active RPF Officer associated with the relevant station.
Investigation: The assigned officer investigates the report and updates its progress.
Recovery Confirmation: If the missing item is found, the officer informs the station administrator.
Report Closure: The administrator verifies the recovery and closes the report.
Passenger Notification: An email notification is sent to the passenger informing them that their missing belongings have been recovered.
Train Tracking and Next Station Prediction

One of the important components of RailSahay is its train tracking mechanism.

The application uses Selenium to access the National Train Enquiry System (NTES) and retrieve the station list of a selected train, including available platform information.

RailSahay uses the asterisk (*) displayed alongside platform information as an indicator in its prediction logic.

The logic works as follows:

Stations without an asterisk are treated as already visited.
Stations with an asterisk are treated as upcoming stations whose platforms are not yet confirmed or may be dynamic.
The first station in the displayed sequence containing an asterisk is selected as the train's likely next stoppage.

Example:

Suppose NTES displays the following station information:

Station	Platform Information	Interpretation
CSMT	Platform 3	Already visited
Byculla	Platform 2	Already visited
Dadar	Platform *	Likely next stoppage
Thane	Platform *	Upcoming station
Kalyan	Platform *	Upcoming station

In this case, RailSahay selects Dadar as the likely next stoppage.

Note: This is a heuristic based on the information displayed by NTES. It should not be considered a guaranteed real-time train location or confirmed next-station prediction.

Manual Next Station Fallback

Automatic train tracking depends on the availability and accessibility of NTES.

If automatic train tracking fails, RailSahay switches to a manual method and asks the user to enter the train's next stoppage if they know it.

This allows the report submission and station-based officer assignment process to continue even when automatic train information retrieval is unavailable.

### Account Management

RailSahay uses role-based access for Passengers, RPF Officers, and Station Administrators.

Account creation is handled differently depending on the user role.

Passenger accounts can be created directly through the public registration interface.
RPF Officer and Administrator accounts cannot be created through public registration.
A utility script named backup_account.py provisions predefined sample Officer and Administrator accounts.
The script also inserts sample station records for stations that are not already present in the database.
Passengers must provide a valid email address because it is used for OTP-based password recovery and email notifications.

This approach simplifies initial setup and demonstration while preventing unrestricted creation of privileged accounts.

### Database Structure

RailSahay uses SQLite3 as its database management system.

Two utility scripts are provided for initial database configuration.

`db_setup.py`

This script creates the `railsahay.db` database file along with the required tables, relationships, and database schema.

`backup_account.py`

This script inserts initial sample data required by the application.

It performs the following operations:

Inserts sample station records if they do not already exist.
Creates sample Administrator accounts.
Creates sample RPF Officer accounts associated with their respective stations.
Avoids creating duplicate sample records when the script is designed to check for existing entries.

Passenger accounts are not pre-created. Passengers must register through the application.

### Live Deployment and Limitations

RailSahay is currently deployed on PythonAnywhere and can be accessed through the following link:

Live Application: https://shazaan.pythonanywhere.com

However, the application is hosted using PythonAnywhere's free-tier services, which come with certain restrictions.

As a result, some functionalities may not work as intended in the live deployment.

Current Deployment Limitations
Live Train Tracking: Selenium-based NTES retrieval may be unavailable due to hosting and network restrictions.
Email Functionality: OTP emails and automated passenger email notifications may not work because of email and SMTP restrictions.
Available Alternatives

Although these limitations affect certain automated features, the application includes fallback handling wherever possible.

For example, if automatic train tracking fails, users are prompted to manually enter the train's next stoppage if they know it.

This allows the remaining report submission and officer assignment workflow to continue without depending entirely on automatic train tracking.

For the complete experience, running the project locally is recommended.

Installation and Setup

Detailed installation instructions for Windows, Linux, and macOS are provided separately.

Please refer to the following guide:

Installation and Setup Guide – `setup_readme.md`

The guide covers:

Automatic setup using `setup.sh` and `setup.bat`.
Manual virtual environment creation and activation.
Installing dependencies from `requirements.txt`.
Database initialization using `db_setup.py`.
Sample account initialization using `backup_account.py`.
Running the application.
Design Philosophy

RailSahay follows a formal railway/government-inspired design approach.

The interface focuses on clarity, usability, and simplicity, with separate dashboards and functionalities for each user role.

The objective was to build something that feels like a practical railway assistance system rather than a conventional lost-and-found website.

Project Goal

The primary goal of RailSahay is to establish a centralized, technology-driven coordination platform that makes reporting lost belongings and managing their recovery more structured and efficient.

By combining passenger reporting, railway information retrieval, workload-based officer assignment, and recovery tracking, RailSahay attempts to bridge the gap between passengers who lose their belongings and the railway personnel responsible for assisting them.

Developed with Python and Flask.

### A Note from the Developer

RailSahay is my first project in web development and also my first experience working with GitHub. I have also used AI tools throughout the development process to help with learning, problem-solving, debugging, and implementation.

While AI assisted me in various parts of development, this project has been a valuable learning experience, helping me understand how different technologies work together to build a functional application.

I have tried my best to make this project functional, organized, and useful. However, since I am still learning, there might be some mistakes, bugs, or areas that could be improved.

I would genuinely appreciate your understanding and constructive feedback. Suggestions, bug reports, and recommendations for improvement are always welcome.

Thank you for taking the time to explore my project!
