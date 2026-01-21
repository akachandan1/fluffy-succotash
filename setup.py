"""Setup configuration for AEO App."""
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="aeo-app",
    version="1.0.0",
    author="AEO Team",
    description="Answer Engine Optimization for eCommerce brands",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/aeo-app",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.10",
    install_requires=[
        "fastapi>=0.109.0",
        "uvicorn[standard]>=0.27.0",
        "pydantic>=2.5.3",
        "pydantic-settings>=2.1.0",
        "openai>=1.10.0",
        "anthropic>=0.18.0",
        "langchain>=0.1.4",
        "beautifulsoup4>=4.12.3",
        "httpx>=0.26.0",
        "chromadb>=0.4.22",
        "python-dotenv>=1.0.1",
        "tenacity>=8.2.3",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.4",
            "pytest-asyncio>=0.23.3",
            "pytest-cov>=4.1.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "aeo=cli:main",
        ],
    },
)
