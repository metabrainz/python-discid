version := 1.4.2

build:
	uv build .

upload: build
	uv publish dist/discid-$(version).tar.gz dist/discid-$(version)-*.whl

check:
	pytest --verbose

disccheck:
	PYTHON_DISCID_TEST_DEVICE=1 pytest --verbose

doc:
	cd doc && make dirhtml

version:
	sed -i -e 's/\(__version__\s=\s"\)[0-9.]\+[0-9a-z.-]*/\1$(version)/' \
		discid/__init__.py
	sed -i -e 's/\(version = "\)[0-9.]\+[0-9a-z.-]*/\1$(version)/' \
		pyproject.toml

clean:
	rm -f *.pyc discid/*.pyc
	rm -rf __pycache__ discid/__pycache__ doc/_build
	rm -f dist/discid-*.tar.gz
	rm -f dist/discid-*.whl

.PHONY: doc build upload check disccheck version clean
