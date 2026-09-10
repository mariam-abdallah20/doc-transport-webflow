@echo off
echo Running removeHtml.py...
py removeHtml.py

echo.
echo Adding and pushing first commit...
git add .
git commit -m "new release"
git push

echo.
echo Running xmlGen.py...
py xmlGen.py

echo.
echo Adding and pushing second commit...
git add .
git commit -m "new release"
git push

echo.
echo Done!
pause