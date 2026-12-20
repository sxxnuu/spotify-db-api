# 🎵 Spotify Database & REST API

A team project focused on designing a relational database and implementing RESTful APIs inspired by Spotify's core features.

The project covers the complete backend development process, including **database modeling, SQL query implementation, REST API development, and API testing**.

> This is an educational project inspired by Spotify. It is not affiliated with Spotify and does not use the official Spotify API.

---

## 📌 Project Overview

The goal of this project was to analyze the data requirements of Spotify's user interface and implement the corresponding database structure and backend APIs.

We selected four main features of Spotify:

- Weekly Music Charts
- Artist Profiles
- Liked Songs
- Playlist Management

We designed a unified relational database to manage shared entities such as users, tracks, albums, artists, and playlists.

The backend was implemented using **Python, Flask, and MySQL**, with each feature organized into separate Flask Blueprints.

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

## 🛠 Tech Stack

### Backend
- Python
- Flask
- Flask Blueprint
- PyMySQL
- Pandas

### Database
- MySQL 8.x
- SQL
- Relational Database Design
- Entity-Relationship Modeling
- Database Normalization

### Development Tools
- Visual Studio Code
- MySQL Workbench
- Postman
- Git & GitHub

---

## 🏗 System Architecture

The backend follows a modular architecture using Flask Blueprints.

```text
              API Client (Postman)
                       |
                       v
                Flask REST API
                  (spotify.py)
                       |
         +-------------+-------------+
         |             |             |
         v             v             v
      chart.py      artist.py      liked.py
                                      |
                                      |
                                 playlist.py

             Flask Blueprint Modules
                       |
                       v
                    PyMySQL
                       |
                       v
                  MySQL Database
```

Each module is responsible for a specific feature, while the modules share the same database schema.

### Backend Modules

| Module | Responsibility | APIs |
|---|---|---|
| chart.py | Weekly charts and playlist following | 5 |
| artist.py | Artist information and recommendations | 11 |
| liked.py | Liked songs and shared features | 10 |
| playlist.py | Playlist management | 8 |
| **Total** | | **34** |

---

## 🗄 Database Design

The relational database consists of **16 tables and 24 foreign keys**.

The database was designed to reduce data redundancy and maintain data integrity across multiple features.

### Entity Relationship Diagram

![Spotify Database ERD](docs/erd.png)

### Core Entities

| Entity | Description |
|---|---|
| USERS | Stores user information |
| ARTIST | Stores artist profiles |
| ALBUM | Stores album information |
| TRACK | Stores music track information |
| PLAYLIST | Stores playlist metadata |
| TAG | Stores genre and mood tags |

### Relationship Tables

The database includes relationship tables to model many-to-many relationships.

Examples:

- `TRACK_ARTIST`: Tracks and participating artists
- `PLAYLIST_TRACK`: Tracks included in playlists
- `PLAYLIST_MEMBER`: Playlist collaborators
- `SAVED_TRACK`: User-liked tracks
- `TRACK_TAG`: Track genres and mood tags
- `ARTIST_FOLLOW`: User-artist following relationships

### Database Integrity

The database uses:

- Primary Keys (PK)
- Foreign Keys (FK)
- Composite Primary Keys
- UNIQUE Constraints
- CHECK Constraints
- CASCADE / RESTRICT delete rules

Candidate keys and functional dependencies were also examined as part of the normalization review.

---

## 🚀 Key Features

### 1. Weekly Music Charts

Implemented APIs for retrieving weekly chart information and managing saved charts.

**Features**
- Retrieve weekly chart information
- Retrieve ranked tracks
- Compare chart positions with the previous week
- Follow and unfollow playlists

### 2. Artist Profiles

Implemented APIs for retrieving artist information and related music data.

**Features**
- Retrieve artist profiles
- Retrieve popular tracks and albums
- Follow and unfollow artists
- Retrieve related playlists
- Recommend similar artists
- Generate play and shuffle queues

### 3. Liked Songs

Implemented APIs for managing and browsing a user's liked tracks.

**Features**
- Retrieve liked tracks
- Sort tracks
- Filter tracks by tags
- Generate shuffled track queues
- Add and remove liked tracks
- Manage download records

### 4. Playlist Management

Implemented APIs for managing user-created playlists.

**Features**
- Retrieve playlist information
- Search and sort playlist tracks
- Add and remove tracks
- Update playlist information
- Delete playlists
- Retrieve playlist collaborators
- Invite collaborators

### 5. Shared APIs

Common API functionalities include:

- Retrieve the most recent playback record
- Record playback events
- Add and remove liked tracks
- Manage track download records

> Actual music streaming and real-time playback control are not included.

---

## 👩‍💻 My Contributions

This was a five-member team project.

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

**1. Track Search and Sorting**

- Implemented track searches using SQL queries.
- Supported searching by track, album, and artist information.
- Implemented multiple sorting options.
- Used predefined sorting conditions to prevent unsafe dynamic SQL expressions.

**2. Playlist CRUD Operations**

- Implemented endpoints for retrieving, updating, and deleting playlists.
- Developed track addition and removal functionality.
- Prevented duplicate track insertion using database constraints and API-level validation.

**3. Collaborator Management**

- Implemented collaborator retrieval and invitation APIs.
- Distinguished playlist owners from collaborators.
- Applied permission checks to playlist operations.

**4. Database Transactions and Concurrency**

- Used database transactions for data modification.
- Applied `SELECT ... FOR UPDATE` during track insertion to handle concurrent updates.
- Used database constraints to maintain consistent playlist track positions.

---

## 📡 API Examples

### Retrieve Playlist Information

```http
GET /api/playlists/4?user_id=2
```

### Retrieve Playlist Tracks

```http
GET /api/playlists/4/tracks?user_id=2
```

### Search Playlist Tracks

```http
GET /api/playlists/4/tracks?q=love&user_id=2
```

### Add a Track

```http
POST /api/playlists/4/tracks
Content-Type: application/json
```

```json
{
  "user_id": 2,
  "track_id": 24
}
```

### Update Playlist Information

```http
PATCH /api/playlists/4
Content-Type: application/json
```

```json
{
  "user_id": 2,
  "title": "My Updated Playlist"
}
```

For the complete API specifications, see `endpoint_tree.txt` and `docs/DB_Report.docx`.

---

## 📂 Project Structure

```text
spotify-db-api/
│
├── code/
│   ├── chart.py
│   ├── artist.py
│   ├── liked.py
│   └── playlist.py
│
├── docs/
│   ├── DB_Report.docx
│   └── erd.png
│
├── readme/
├── view_image/
│
├── spotify.py
├── schema.sql
├── seed.sql
├── endpoint_tree.txt
├── Spotify_API.postman_collection.json
│
├── requirements.txt
├── .env.example
├── .gitignore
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

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the required packages:

```bash
pip install -r requirements.txt
```

### 3. Configure the Database

Make sure MySQL 8.x is installed and running.

Execute the SQL scripts in the following order:

1. `schema.sql`
2. `seed.sql`

These scripts create the database schema and insert sample data.

**Warning:** `schema.sql` recreates project tables. Back up existing data before running it.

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

Use Postman or a browser to test GET requests.

Example:

```text
http://127.0.0.1:5001/api/playlists/4?user_id=2
```

A Postman collection is included in the repository.

---

## ⚠️ Limitations

The project was developed for educational purposes and has the following limitations:

- No frontend implementation
- No actual music streaming
- No real-time playback state management
- No login or token-based authentication
- Some differences in response formats between API modules

The current implementation uses user IDs supplied in API requests instead of authenticated user sessions.

Therefore, it should not be deployed as a production service without additional security improvements.

---

## 🔮 Future Improvements

Potential improvements include:

- Implementing a frontend interface
- Adding user authentication and authorization
- Standardizing API response formats
- Introducing automated API tests
- Improving error handling and validation
- Integrating the backend with a web application

---

## 📄 Documentation

For detailed database design, SQL queries, API specifications, and implementation explanations, refer to:

- `docs/DB_Report.docx`
- `endpoint_tree.txt`
- `Spotify_API.postman_collection.json`

---

## 👥 Project Information

**Database Systems — Team Project**

**Team Size:** 5 members

**My Role:** Playlist Management REST API Development

**Technologies:** Python, Flask, MySQL, PyMySQL, Pandas, Postman

---

*This project was developed for educational purposes and is not affiliated with Spotify.*