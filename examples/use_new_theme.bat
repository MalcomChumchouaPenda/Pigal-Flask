@echo off

REM ============================================
REM 1. Nettoyage de l'ancien projet
REM ============================================
if exist "MyProject" (
    rmdir /s /q "MyProject"
)

REM ============================================
REM 2. Creation du nouveau projet
REM ============================================
pigal create-project MyProject

REM ============================================
REM 3. Changement du theme
REM ============================================
cd MyProject
pigal import-theme ../darkly_demo.zip


REM ============================================
REM 4. Demarrage du serveur de developpement
REM ============================================
flask run --debug

REM ============================================
REM 5. Retour au repertoire parent et nettoyage
REM ============================================
cd ..
rmdir /s /q "MyProject"

@echo on