.PHONY: test test-verbose tox ci-test ci-fast ci-nightly ci-lint ci-sec ci-audit ci-prohibit ci-secrets ci-artifacts ci db-upgrade health lock

# Run tests with pytest plugin autoload disabled for stability
test:
	PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q

test-verbose:
	PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest

tox:
	tox -q

# CI gating
ci-test:
	PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -W error -p pytest_cov --cov=src \
		--cov-report=term-missing --cov-report=xml:coverage.xml \
		--junitxml=junit.xml --cov-fail-under=70 -q

ci-fast:
	PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest --maxfail=1 -q

ci-nightly:
	PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q --count=3

ci-lint:
	ruff check --select E,F,I,UP,PL .

ci-sec:
	bandit -q -r src -ll

ci-audit:
	pip-audit -q

ci-prohibit:
	@! grep -R -n 'Inspector\\.from_engine' src || (echo 'Forbidden pattern: Inspector.from_engine in src/' && exit 1)
	@! grep -R -n 'datetime\\.utcnow' src || (echo 'Forbidden pattern: datetime.utcnow in src/' && exit 1)
	@! grep -R -n 'print\\(' src || (echo 'Forbidden pattern: print( in src/' && exit 1)
	@! grep -R -n 'evidence/' src || (echo 'Forbidden reference: evidence/ in src/' && exit 1)
	@! grep -R -n '\\.env' src || (echo 'Forbidden reference: .env in src/' && exit 1)
	@(! git ls-files -- 'evidence/*' | grep .) || (echo 'evidence/ is versioned; remove and add to .gitignore' && exit 1)

ci-secrets:
	@command -v gitleaks >/dev/null || (echo 'gitleaks not installed' && exit 1)
	gitleaks detect --no-banner --redact
	@command -v detect-secrets >/dev/null || (echo 'detect-secrets not installed' && exit 1)
	detect-secrets scan --all-files

ci-artifacts:
	python scripts/export_health_log_sample.py

ci: ci-prohibit ci-lint ci-sec ci-audit ci-secrets ci-test ci-artifacts

# DB migration
db-upgrade:
	alembic upgrade head

# Healthcheck (requiere servidor en localhost:8000)
health:
	curl -sS http://localhost:8000/health | jq . || curl -sS http://localhost:8000/health

# Lock current environment to constraints/requirements.lock.txt
lock:
	mkdir -p constraints
	pip freeze > constraints/requirements.lock.txt