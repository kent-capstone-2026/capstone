mod? backend
mod? frontend

bootstrap:
    test -d backend || git clone https://github.com/kent-capstone-2026/backend.git
    test -d frontend || git clone https://github.com/kent-capstone-2026/frontend.git
