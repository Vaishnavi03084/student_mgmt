# 🎓 Student Management System

![Django](https://img.shields.io/badge/Django-5.2.6-green)
![Python](https://img.shields.io/badge/Python-3.13-blue)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-purple)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Status](https://img.shields.io/badge/Status-Production_Ready-brightgreen)

## 📋 Overview

A comprehensive, feature-rich **Student Management System** built with Django that streamlines student data management for educational institutions. This full-stack application provides an intuitive interface for managing student records, tracking academic performance, and facilitating communication between administrators and students.

## ✨ Features

### 🔐 Authentication & Security
- User registration with role-based permissions (Admin/Staff)
- Secure login/logout system
- Session management with login count tracking
- Cookie-based user preferences
- CSRF protection and password hashing

### 📚 Student Management (CRUD)
- ➕ Add new students with photo uploads
- 👁️ View detailed student profiles
- ✏️ Edit/update student information
- 🗑️ Delete student records
- 🖼️ Student photo upload support

### 🔍 Advanced Search & Filtering
- Filter by department (CS, IT, EE, ME, CE)
- Filter by academic year (1st-4th Year)
- Search by name, ID, or email
- Sort by multiple criteria (ID, Name, GPA, Department)
- Real-time search results

### 📊 Analytics Dashboard
- Department-wise student distribution
- Year-wise enrollment statistics
- GPA performance analytics
- Interactive charts using Chart.js
- Average GPA calculation
- Visual data representation

### 📧 Email Integration
- Automated welcome emails for new students
- Bulk email sending to selected students
- Beautiful HTML email templates
- Gmail SMTP integration
- Email logs and error handling

### 📖 Course Management
- Create and manage courses
- Student enrollment in courses
- Track course credits and departments
- Enrollment history

### 🚀 REST API
- API endpoints for student data
- Chart data API for analytics
- JSON response format
- Ready for mobile app integration

## 🛠️ Tech Stack

| Category | Technologies |
|----------|--------------|
| **Backend** | Django 5.2.6, Python 3.13 |
| **Frontend** | Bootstrap 5, HTML5, CSS3 |
| **JavaScript** | Chart.js, Vanilla JS |
| **Database** | SQLite (Development), PostgreSQL (Ready) |
| **Email** | Gmail SMTP |
| **Deployment** | Ready for Heroku, PythonAnywhere, Render |

## 📸 Screenshots

### Dashboard View
![Dashboard](https://via.placeholder.com/800x400?text=Dashboard+View)

### Student List with Filters
![Student List](https://via.placeholder.com/800x400?text=Student+List)

### Analytics Dashboard
![Analytics](https://via.placeholder.com/800x400?text=Analytics)

> *Note: Add your actual screenshots here*

## 🚀 Quick Start

### Prerequisites
- Python 3.13+
- pip
- Git

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/Vaishnavi03084/student-management-system.git
cd student-management-system
