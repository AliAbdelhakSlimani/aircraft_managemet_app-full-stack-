

# ✈️ Aircraft Management System

A full-stack web application for managing aircraft, flights, sensors, communications, and crew members.

---

## 🚀 Overview
The *Aircraft Management System* is a full-stack project built with *Django REST Framework* for the backend and *Next.js (React)* for the frontend.  New: Desktop frontend with Electron Framework
It provides an intuitive dashboard for users to manage aircraft data, monitor sensors and flight communications, and handle crew information efficiently.

The system integrates multiple features such as aircraft tracking, crew management, and certification management — all accessible through a clean, modern web interface.

---

## 🧩 Features

- ✈️ Aircraft management (details, status, maintenance scheduling)
- 🧑‍✈️ Crew management and certification tracking
- 🛰️ Sensor and communication monitoring
- 🗺️ Flight tracking with status and performance data
- 🔐 User authentication (registration & login)
- ⚙️ REST API integrated with a Next.js frontend
- 🐳 Docker-based containerized deployment

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-------------|
| *Frontend* | Next.js (React) + Electron (Desktop)|
| *Backend* | Django, Django REST Framework |
| *Database* | SQLite (development) / PostgreSQL (production ready) |
| *Deployment* | Docker |
| *Version Control* | Git & GitHub |


### FrontEnd
- Next.js 16 (App Router)  
- React 19 + TypeScript  
- Electron 39  
- Tailwind CSS + Radix UI + Lucide icons  
- Electron Builder (portable exe)

### Lancement rapide(Frontend)
```bash
npm install
npm run electron-dev    # développement avec hot-reload
npm run pack            # génère AirManager_Pro_X.X.X_Portable.exe
