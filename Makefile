.PHONY: up down logs ps reset test lint

up:      ## Démarre toute la stack
	docker compose up -d --build
down:    ## Arrête la stack (données conservées)
	docker compose down
logs:    ## Suit les logs
	docker compose logs -f
ps:      ## État des services
	docker compose ps
reset:   ## ATTENTION : arrête et SUPPRIME toutes les données
	docker compose down -v
test:    ## Tests du backend
	cd backend && python -m pytest
lint:    ## Vérification de style
	cd backend && ruff check .
