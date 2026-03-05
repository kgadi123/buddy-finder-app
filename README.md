Buddy Finder – Study Buddy Matching Platform
Video Demo: https://youtu.be/lAhGL8iiMe8
Author: Mokgadi Magongwa

Description

Buddy Finder is a web-based application designed to help students find and connect with compatible study partners. Many students struggle to find reliable peers who share similar subjects, schedules, and study goals. Buddy Finder solves this problem by providing a simple, centralized platform where students can create profiles, search for matches, and send study connection requests.

Instead of relying on random group chats or word of mouth, Buddy Finder allows users to discover study buddies based on real data such as subject, availability, and preferred location. The platform makes forming study partnerships faster, easier, and more reliable.

Project Overview

The idea for Buddy Finder came from observing how difficult it can be to coordinate study sessions with classmates. Students often want accountability and motivation, but they lack a structured way to find peers who match their needs. Buddy Finder bridges this gap by offering a dedicated study-matching system that is easy to use and accessible to all students.

The goal of this project is to demonstrate full-stack web development skills while creating a practical tool that could be used on real campuses.

Technologies Used
Backend

Flask (Python) – Lightweight web framework for routing and logic

SQLAlchemy – ORM for managing database operations

Flask-Login – Handles user authentication and sessions

SQLite – Simple database for storing user and request data

Werkzeug – Secure password hashing

Frontend

HTML5 – Page structure

CSS3 – Styling and layout

Jinja2 – Dynamic HTML templates

Project Structure
buddy_finder/
├── app.py
├── buddy_finder.db
├── README.md
├── templates/
│   ├── homepage.html
│   ├── signup.html
│   ├── login.html
│   ├── profile_setup.html
│   ├── dashboard.html
│   └── requests.html
└── static/
    └── css/style.css

Key Features
1. User Authentication

Users can securely register and log in. Passwords are hashed using Werkzeug, and Flask-Login manages sessions to keep accounts safe.

2. Profile Setup

After registering, users complete a profile with:

Subject or course

Availability

Preferred study location

Optional bio

This data is used to match users with compatible study partners.

3. Search and Discovery

The dashboard allows users to search for buddies using filters such as subject and availability. The results update dynamically so that users only see relevant matches.

4. Connection Requests

Users can send study requests to others. The requests system includes:

My Study Buddies – Accepted connections

Incoming Requests – Pending requests to accept or decline

Sent Requests – Requests you have sent

Each request shows a clear status so users know what is happening.

5. Status Feedback

The interface uses flash messages, badges, and disabled buttons to clearly show actions and request states.

Design Decisions
Why Flask?

Flask was chosen because it is lightweight and flexible. It allowed full control of routing and logic without unnecessary complexity.

Why SQLite?

SQLite is simple and easy to set up. It is perfect for a student project and small-scale deployment.

Database Design

Two main tables are used:

User Table
Stores login details and profile information.

BuddyRequest Table
Links users and tracks request status.

This design allows fast lookups and avoids duplicate data.

UI/UX

The app uses a clean, modern design with card layouts. The requests page is split into three sections to make it easy for users to understand their connections.

Challenges and Solutions

Request State Management
Tracking sent and received requests was complex. This was solved by creating separate queries for each type and combining accepted results.

Duplicate Requests
Users could send the same request twice. This was fixed by checking the database before creating new requests.

Future Enhancements

In-app messaging

Study session scheduling

Group study rooms

Email notifications

Profile pictures

Advanced search filters

How to Run

Install dependencies
pip install flask flask-sqlalchemy flask-login

Run the app
python app.py

Open in browser
http://127.0.0.1:5000

Conclusion

Buddy Finder demonstrates full-stack development skills by combining backend logic, database design, authentication, and frontend interfaces. It solves a real problem faced by students and could be expanded into a fully deployed campus tool.

