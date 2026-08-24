Feature: Database-backed schema creation
  As a platform client
  I want to define a schema with typed fields
  So that a matching table is created in the schemas database

  Scenario: Create a schema and its database table
    Given no schema named "customer_profiles" exists
    When I send a POST request to "/schemas" with the following body:
      """
      {
        "name": "customer_profiles",
        "fields": [
          {"key": "full_name", "value": "Full name", "data_type": "string"},
          {"key": "age", "value": "Customer age", "data_type": "integer"}
        ]
      }
      """
    Then I receive a 200 response
    And the response contains a unique UUID schema id
    And each field contains a unique UUID id
    And the "customer_profiles" table exists in the schemas database
    And the table has an "id" UUID primary key, a "full_name" string column, and an "age" integer column
    And the Alembic migration for the table has been applied before the response is returned

  Scenario: Reject a duplicate schema name
    Given a schema named "customer_profiles" already exists
    When I create a schema named "customer_profiles"
    Then I receive a 409 response
    And the response detail is "Schema name already exists"

  Scenario Outline: Reject an invalid schema definition
    When I create a schema with <invalid_input>
    Then I receive a 422 response
    And no table is created in the schemas database

    Examples:
      | invalid_input                 |
      | an empty name                 |
      | a name containing spaces      |
      | no fields                     |
      | a field key starting with a digit |
      | duplicate field keys          |
      | an unsupported data type      |
