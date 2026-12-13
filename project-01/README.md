# Project 01 — API Data Collector

## Overview

A modular Python automation pipeline designed to retrieve, validate, filter and store data from an external REST API.

This project is the first stage of a project-based Agentic AI and Automation Engineering learning programme.

## Features

- REST API integration
- HTTP requests with timeout and error handling
- JSON response validation
- User-based data filtering
- Automated directory creation
- JSON data persistence
- Console and file logging
- Automated unit and integration testing
- Mocking of external API dependencies

## Technologies

- Python 3.10+
- Requests
- Pathlib
- JSON
- Logging
- Pytest
- Pytest-cov
- Unittest.mock

## System Architecture

External REST API → Data Collection → Data Validation → Data Filtering → Data Storage

The main orchestration function coordinates each stage and returns an appropriate execution status code.

## Installation

Create and activate a Python virtual environment, then install the dependencies.

`python -m pip install -r requirements.txt`

## Usage

Run the application from the project directory:

`python main.py`

The application retrieves records from JSONPlaceholder, validates their structure, selects posts belonging to the configured user and saves the results.

## Generated Outputs

- data/posts.json — Filtered API records
- logs/app.log — Application execution logs

## Testing

Run the automated test suite:

`python -m pytest -v`

Generate a code coverage report:

`python -m pytest --cov=main --cov-report=term-missing`

The test suite covers successful API responses, network failures, invalid data, filtering, file handling and pipeline orchestration.

## Engineering Principles

- Separation of concerns
- Modular software design
- Defensive programming
- Exception handling
- Observability
- Automated testing
- Reusability

## Current Limitations

- The application uses a sample public API.
- Configuration is defined in the Python source code.
- Requests are synchronous.
- Automatic retries are not yet implemented.
- File writes are not fully atomic.

## Future Improvements

- Configurable API parameters
- Environment-based configuration
- Retry mechanisms
- Scheduled execution
- Webhook integration
- n8n workflow integration
- AI agent tool integration

## Learning Objectives

This project establishes the software engineering foundations required to build reliable automation workflows and agentic AI applications.

## Author

Developed as part of an Agentic AI and Automation Engineering portfolio.