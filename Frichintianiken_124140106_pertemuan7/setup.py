from setuptools import find_packages, setup

requires = [
    'pyramid>=2.0.2',
    'pyramid-jinja2>=2.10',
    'pyramid-retry>=2.1.1',
    'pyramid-tm>=2.5',
    'sqlalchemy>=2.0.31',
    'psycopg2-binary>=2.9.10',
    'alembic>=1.13.0',
    'zope.sqlalchemy>=3.1',
    'transaction>=4.0',
    'marshmallow>=3.19.0,<4.0.0',
    'python-dotenv>=1.0.0',
    'waitress>=3.0.0',
]

tests_require = [
    'pytest>=7.4.0',
    'webtest>=3.0.0',
]

setup(
    name='library_api',
    version='0.1.0',
    description='REST API Katalog Buku & Kategori menggunakan Pyramid, SQLAlchemy, Alembic, dan Marshmallow',
    author='Frichintia Niken Gita Natasyah',
    packages=find_packages(exclude=['tests']),
    include_package_data=True,
    zip_safe=False,
    extras_require={
        'testing': tests_require,
    },
    install_requires=requires,
    entry_points={
        'paste.app_factory': [
            'main = library_api:main',
        ],
        'console_scripts': [
            'initialize_library_api_db = library_api.scripts.initialize_db:main',
        ],
    },
)
