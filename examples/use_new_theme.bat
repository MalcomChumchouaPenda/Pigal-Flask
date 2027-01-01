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
pigal create-project my_project

REM ============================================
REM 3. Changement du theme
REM ============================================
cd my_project
pigal import-theme ../darkly_demo.zip
pigal use-theme darkly


REM ============================================
REM 4. Demarrage du serveur de developpement
REM ============================================
flask run --debug

REM ============================================
REM 5. Retour au repertoire parent et nettoyage
REM ============================================
cd ..
rmdir /s /q "my_project"

@echo on