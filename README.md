A secure Cake Delivery and Management System Backend built with FastAPI and JWT Authentication.
# 🍰 CakebyAfiah - Backend API

This repository houses the backend services for a Cake Delivery and Management application. Built using **FastAPI** and **Python**, the primary focus of this project was to design a robust API architecture while implementing industry-standard security patterns.

## 🚀 Key Achievements & Technical Features

* **JWT-Based Authentication:** Instead of session tokens, I implemented stateless authentication using JSON Web Tokens (JWT). Passwords are encrypted using the `bcrypt` hashing algorithm via `passlib` to ensure complete data security.
* **Role-Based Workflow:** Developed clean API boundaries separating customer and admin actions. The general cake catalog is publicly fetchable, while adding new inventory requires admin privileges validated via custom token parsing.
* **Dynamic Order Tracking:** Built a personalized order history endpoint (`/orders/me`) that decodes authorization payloads dynamically to fetch user-specific records, preventing horizontal privilege escalation.
* **Secure Environment Configuration:** Kept configuration decoupled from the codebase by managing sensitive variables (like JWT secret keys and encryption algorithms) through localized `.env` variables and properly updating `.gitignore` to avoid key leakage.

## 🛠️ Tech Stack & Dependencies

* **Core Framework:** FastAPI (Python)
* **Security & Tokens:** PyJWT, Passlib (with Bcrypt)
* **Environment Management:** Python-dotenv
