@echo off

REM ============================================
REM 1. Nettoyage de l'ancien projet
REM ============================================
if exist "my_project" (
    rmdir /s /q "my_project"
)

REM ============================================
REM 2. Creation du nouveau projet
REM ============================================
pigal create-project my_project --template factory

REM ============================================
REM 3. Demarrage du serveur de developpement
REM ============================================
cd my_project
flask --app app:create_app run --debug

REM ============================================
REM 4. Retour au repertoire parent et nettoyage
REM ============================================
cd ..
rmdir /s /q "my_project"

@echo on