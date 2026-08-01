warning: in the working copy of 'backend/app.py', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'frontend/admin.html', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'frontend/dashboard.html', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'frontend/index.html', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'frontend/login.html', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'frontend/register.html', LF will be replaced by CRLF the next time Git touches it
warning: in the working copy of 'frontend/report.html', LF will be replaced by CRLF the next time Git touches it
[1mdiff --git a/backend/app.py b/backend/app.py[m
[1mindex 1a02c76..60067a7 100644[m
[1m--- a/backend/app.py[m
[1m+++ b/backend/app.py[m
[36m@@ -28,6 +28,7 @@[m [mCORS(app,[m
          "http://127.0.0.1:5500",[m
          "http://localhost:5500",[m
          "https://civilint.vercel.app",[m
[32m+[m[32m         "https://*.vercel.app",[m
          "*"[m
      ])[m
 [m
[36m@@ -43,4 +44,4 @@[m [mwith app.app_context():[m
     print("✅ Database ready!")[m
 [m
 if __name__ == '__main__':[m
[31m-    app.run(debug=True, port=5000)[m
\ No newline at end of file[m
[32m+[m[32m    app.run(debug=True, port=5000)[m
[1mdiff --git a/frontend/admin.html b/frontend/admin.html[m
[1mindex 19def94..126c934 100644[m
[1m--- a/frontend/admin.html[m
[1m+++ b/frontend/admin.html[m
[36m@@ -52,7 +52,7 @@[m
     </div>[m
 [m
     <script>[m
[31m-        const API = 'http://127.0.0.1:5000';[m
[32m+[m[32m        const API = 'https://civilint.onrender.com';[m
         let allComplaints = [];[m
 [m
         function categoryIcon(category) {[m
[1mdiff --git a/frontend/dashboard.html b/frontend/dashboard.html[m
[1mindex c9f1de5..22a0170 100644[m
[1m--- a/frontend/dashboard.html[m
[1m+++ b/frontend/dashboard.html[m
[36m@@ -53,7 +53,7 @@[m
     </div>[m
 [m
     <script>[m
[31m-        const API = 'http://127.0.0.1:5000';[m
[32m+[m[32m        const API = 'https://civilint.onrender.com';[m
         let allComplaints = [];[m
 [m
         function categoryIcon(category) {[m
[1mdiff --git a/frontend/index.html b/frontend/index.html[m
[1mindex 0b65bdc..281e49f 100644[m
[1m--- a/frontend/index.html[m
[1m+++ b/frontend/index.html[m
[36m@@ -73,7 +73,7 @@[m
     <footer>© 2024 CiviLint. Built for cleaner, safer cities.</footer>[m
 [m
     <script>[m
[31m-        const API = 'http://127.0.0.1:5000';[m
[32m+[m[32m        const API = 'https://civilint.onrender.com';[m
 [m
         async function loadStats() {[m
             try {[m
[1mdiff --git a/frontend/login.html b/frontend/login.html[m
[1mindex d2e8259..6d8e7ea 100644[m
[1m--- a/frontend/login.html[m
[1m+++ b/frontend/login.html[m
[36m@@ -30,7 +30,7 @@[m
     </div>[m
 [m
     <script>[m
[31m-        const API = 'http://127.0.0.1:5000';[m
[32m+[m[32m        const API = 'https://civilint.onrender.com';[m
         const alertBox = document.getElementById('alert-box');[m
 [m
         function showAlert(message, type) {[m
[1mdiff --git a/frontend/register.html b/frontend/register.html[m
[1mindex 40e4270..377b75b 100644[m
[1m--- a/frontend/register.html[m
[1m+++ b/frontend/register.html[m
[36m@@ -55,7 +55,7 @@[m
     </div>[m
 [m
     <script>[m
[31m-        const API = 'http://127.0.0.1:5000';[m
[32m+[m[32m        const API = 'https://civilint.onrender.com';[m
         const alertBox = document.getElementById('alert-box');[m
 [m
         function showAlert(message, type) {[m
[1mdiff --git a/frontend/report.html b/frontend/report.html[m
[1mindex 676b0bd..bbe77b8 100644[m
[1m--- a/frontend/report.html[m
[1m+++ b/frontend/report.html[m
[36m@@ -79,7 +79,7 @@[m
 [m
     <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>[m
     <script>[m
[31m-        const API = 'http://127.0.0.1:5000';[m
[32m+[m[32m        const API = 'https://civilint.onrender.com';[m
         const alertBox = document.getElementById('alert-box');[m
         const map = L.map('map').setView([13.0827, 80.2707], 13);[m
         let marker;[m
