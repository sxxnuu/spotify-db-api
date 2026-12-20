# 🎵 Spotify Database & REST API

A database design and REST API development project inspired by Spotify's core features.

This project focuses on **relational database modeling, SQL query implementation, and backend API development** using Python, Flask, and MySQL.

> This is an educational team project inspired by Spotify. It is not affiliated with Spotify and does not use the official Spotify API.

---

## 📌 Project Overview

The goal of this project was to analyze Spotify's mobile application screens and design a relational database and REST APIs to support their underlying functionality.

We selected four main features:

- Weekly Music Charts
- Artist Profiles
- Liked Songs
- Playlist Management

Rather than designing separate databases for each screen, we built a unified relational database that manages shared entities and relationships.

The backend was implemented using Flask Blueprints, allowing each feature to be developed independently and integrated into a single application.

### Project Highlights

| Category | Description |
|---|---|
| Project Type | University Database Team Project |
| Team Size | 5 members |
| Database | MySQL 8.x |
| Backend | Python, Flask |
| Database Tables | 16 |
| Foreign Keys | 24 |
| REST API Endpoints | 34 method-path combinations |
| API Testing | Postman |

---

## 📱 Target Spotify Screens

We analyzed four Spotify mobile app screens to identify their data requirements, entity relationships, and API functionalities.

The screenshots below show the original interfaces used as references during database and API design.

| Weekly Music Charts | Artist Profile |
|:---:|:---:|
| <img src="view_image/chart_view.png" width="230"> | <img src="view_image/artist_view1.png" width="230"> |

| Liked Songs | Playlist Management |
|:---:|:---:|
| <img src="view_image/liked_view.png" width="230"> | <img src="view_image/playlist_view.jpeg" width="230"> |

*These screenshots are references from the original Spotify application. This project implements backend APIs, not the displayed user interfaces.*

---

## 🛠 Tech Stack

| Category | Technologies |
|---|---|
| Backend | Python, Flask, Flask Blueprint |
| Database | MySQL 8.x, SQL |
| Database Connectivity | PyMySQL |
| Data Processing | Pandas |
| API Testing | Postman |
| Development Tools | VS Code, MySQL Workbench, Git, GitHub |

---

## 🏗 System Architecture

The backend is organized into four Flask Blueprints, each responsible for a specific feature.

```mermaid
flowchart TD
    A[Postman / API Client] --> B[Flask Server - spotify.py]

    B --> C[chart.py]
    B --> D[artist.py]
    B --> E[liked.py]
    B --> F[playlist.py]

    C --> G[(MySQL Database)]
    D --> G
    E --> G
    F --> G
```

### Backend Modules

| Module | Responsibility | APIs |
|---|---|---|
| `chart.py` | Weekly charts and playlist following | 5 |
| `artist.py` | Artist information and recommendations | 11 |
| `liked.py` | Liked songs and shared APIs | 10 |
| `playlist.py` | Playlist management | 8 |
| **Total** | | **34** |

Each module shares the same relational database schema.

---

## 🗄 Database Design

The database consists of **16 relational tables and 24 foreign keys**.

It was designed to reduce data redundancy, represent complex relationships, and maintain data integrity across multiple features.

### Entity Relationship Diagram

![Spotify Database ERD](docs/erd.png)

### Core Entities

| Entity | Description |
|---|---|
| `USERS` | User information |
| `ARTIST` | Artist profiles |
| `ALBUM` | Album information |
| `TRACK` | Music track information |
| `PLAYLIST` | Playlist metadata |
| `TAG` | Genre and mood tags |

### Key Relationships

Many-to-many relationships are represented using separate relationship tables.

| Table | Relationship |
|---|---|
| `TRACK_ARTIST` | Tracks and participating artists |
| `PLAYLIST_TRACK` | Playlists and tracks |
| `PLAYLIST_MEMBER` | Playlists and collaborators |
| `SAVED_TRACK` | Users and liked tracks |
| `TRACK_TAG` | Tracks and tags |
| `ARTIST_FOLLOW` | Users and followed artists |

### Data Integrity & Normalization

The database incorporates:

- Primary keys and foreign keys
- Composite primary keys
- UNIQUE and CHECK constraints
- CASCADE and RESTRICT delete rules
- Candidate key and functional dependency analysis

The schema was reviewed to identify data redundancy and potential normalization issues.

---

## 🚀 Key Features

### 1. Weekly Music Charts

- Retrieve weekly chart information and ranked tracks
- Compare rankings with the previous week
- Identify new chart entries
- Follow and unfollow charts or playlists

### 2. Artist Profiles

- Retrieve artist profiles and monthly listener counts
- View popular tracks and albums
- Follow and unfollow artists
- Retrieve related playlists
- Recommend similar artists
- Generate play and shuffle queues

### 3. Liked Songs

- Retrieve liked tracks
- Search through sorting and tag-based filtering
- Display frequently used tag filters
- Generate shuffled track queues
- Add and remove liked tracks
- Manage download records

### 4. Playlist Management

- Retrieve playlist information and track lists
- Search tracks by title, artist, or album
- Sort tracks using predefined criteria
- Add and remove tracks
- Update playlist metadata
- Delete playlists
- Retrieve and invite collaborators

### 5. Shared APIs

- Retrieve the most recent playback record
- Record playback start events
- Add and remove liked tracks
- Manage track download records

Actual audio streaming and real-time playback control are outside the project's scope.

---

## 👩‍💻 My Contributions

This project was developed by a team of five members.

Database modeling and overall feature planning were conducted collaboratively.

**My primary responsibility was implementing the Playlist Management backend (`code/playlist.py`).**

### Playlist REST API Implementation

Implemented **8 REST API method-path combinations**.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/playlists/{playlist_id}` | Retrieve playlist information |
| GET | `/api/playlists/{playlist_id}/tracks` | Search and sort playlist tracks |
| POST | `/api/playlists/{playlist_id}/tracks` | Add a track |
| DELETE | `/api/playlists/{playlist_id}/tracks/{track_id}` | Remove a track |
| PATCH | `/api/playlists/{playlist_id}` | Update playlist information |
| DELETE | `/api/playlists/{playlist_id}` | Delete a playlist |
| GET | `/api/playlists/{playlist_id}/members` | Retrieve collaborators |
| POST | `/api/playlists/{playlist_id}/members` | Invite a collaborator |

### Key Implementation Details

**1. Track Search & Sorting**

- Implemented SQL queries to search tracks by title, artist, and album.
- Supported five sorting options: custom order, title, artist, album, and recently added.
- Used predefined sorting conditions to prevent unsafe dynamic SQL expressions.

**2. Playlist CRUD Operations**

- Implemented playlist retrieval, modification, and deletion.
- Developed track insertion and removal functionality.
- Handled duplicate track insertion using database constraints and API-level validation.

**3. Collaborator Management**

- Implemented collaborator retrieval and invitation APIs.
- Distinguished playlist owners from collaborators.
- Applied permission checks to playlist operations.

**4. Transactions & Concurrency Control**

- Used database transactions for data modification.
- Applied `SELECT ... FOR UPDATE` during track insertion to handle concurrent updates.
- Used database constraints to maintain consistent playlist track positions.

---

## 📡 API Examples

### Search Playlist Tracks

```http
GET /api/playlists/4/tracks?q=love&user_id=2
```

Searches for matching tracks within a playlist.

### Add a Track to a Playlist

```http
POST /api/playlists/4/tracks
Content-Type: application/json
```

**Request Body**

```json
{
  "user_id": 2,
  "track_id": 24
}
```

Adds a track to the selected playlist if the request is valid and the track is not already included.

For the complete API specifications, refer to the project documentation and Postman collection.

---

## 📂 Project Structure

```text
spotify-db-api/
├── code/
│   ├── chart.py
│   ├── artist.py
│   ├── liked.py
│   └── playlist.py
├── docs/
│   ├── DB_Report.docx
│   └── erd.png
├── view_image/
├── spotify.py
├── schema.sql
├── seed.sql
├── requirements.txt
├── Spotify_API.postman_collection.json
└── README.md
```

---

## ⚙️ Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/sxxnuu/spotify-db-api.git
cd spotify-db-api
```

### 2. Install Dependencies

Create a virtual environment:

```powershell
py -m venv .venv
```

Activate it in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the required packages:

```bash
pip install -r requirements.txt
```

### 3. Configure MySQL

Make sure MySQL 8.x is installed and running.

Execute the SQL scripts in the following order:

1. `schema.sql` — Creates the database and tables
2. `seed.sql` — Inserts sample data

**Note:** Running `schema.sql` drops and recreates the project's tables. Back up existing data before execution.

### 4. Run the Flask Server

```bash
python spotify.py
```

If the `MYSQL_PASSWORD` environment variable is not set, the application prompts for the local MySQL password.

The server runs at:

```text
http://127.0.0.1:5001
```

### 5. Test the APIs

Use Postman to send API requests.

Example:

```http
GET http://127.0.0.1:5001/api/playlists/4?user_id=2
```

The repository includes a Postman collection for API testing.

---

## ⚠️ Limitations & Future Improvements

This project was developed for educational purposes.

### Current Limitations

- No frontend implementation
- No actual music streaming
- No real-time playback state management
- No login or token-based authentication
- Some differences in response formats between API modules

User IDs are supplied directly in API requests instead of being obtained from authenticated sessions.

### Future Improvements

- Develop a frontend interface
- Implement authentication and authorization
- Standardize API response formats
- Add automated API testing
- Improve input validation and error handling

---

## 📄 Documentation

Additional project documentation is available in this repository.

- [Database Design & API Implementation Report](docs/DB_Report.docx)
- [API Endpoint List](endpoint_tree.txt)
- [Postman API Collection](Spotify_API.postman_collection.json)

---

*This project is an educational implementation inspired by Spotify and is not affiliated with Spotify.*