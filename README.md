# Django Blog Platform

A robust, full-stack blogging platform built with Django. This project serves as a comprehensive example of modern Django web development, featuring a hybrid architecture that combines standard server-side rendering (SSR) for fast page loads and SEO, alongside a fully decoupled Django REST Framework (DRF) API.

## Features

*   **User Authentication & Profiles:** Secure registration, login, and session management. Each user has an automatically generated profile using Django Signals, allowing for custom bios and profile image uploads.
*   **Content Management:** Users can seamlessly create, read, and delete posts.
*   **Engagement System:** 
    *   **Comments:** Users can discuss posts via a nested commenting system.
    *   **Likes:** An interactive, asynchronous "Like" system built with Vanilla JavaScript and the Fetch API, communicating securely with the backend via CSRF tokens to prevent page reloads.
*   **Search & Pagination:** Built-in search functionality to filter posts by title or content, and robust pagination to handle large datasets efficiently.
*   **Responsive UI:** A clean, modern interface built with Bootstrap 5, customized with vanilla CSS.

## Technical Highlights

*   **Database Optimization:** Heavily optimized database interactions to eliminate the N+1 query problem. Utilizes `select_related` for foreign keys (like Author Profiles) and `prefetch_related` for many-to-many or reverse foreign keys (like Comments and Likes).
*   **Hybrid Architecture:** 
    *   **Frontend:** Standard Django templating (`ListViews`, `DetailViews`) for the main user interface.
    *   **Backend API:** Complete RESTful API endpoints built with Django REST Framework, supporting both Token and Session authentication.
*   **Secure File Handling:** Implements Django's media storage system for secure profile image uploads and validation.

## Tech Stack

*   **Backend:** Python, Django, Django REST Framework
*   **Frontend:** HTML5, CSS3, Vanilla JavaScript, Bootstrap 5
*   **Database:** SQLite (Development) / PostgreSQL Ready
*   **Image Processing:** Pillow

## Setup and Installation

1.  Clone the repository:
    ```bash
    git clone https://github.com/yourusername/blog-project.git
    cd blog-project
    ```

2.  Create and activate a virtual environment:
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows use: venv\Scripts\activate
    ```

3.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

4.  Apply database migrations:
    ```bash
    python manage.py makemigrations
    python manage.py migrate
    ```

5.  Run the development server:
    ```bash
    python manage.py runserver
    ```

6.  Access the application at `http://127.0.0.1:8000/`
