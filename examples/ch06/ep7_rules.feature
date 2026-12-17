Feature: Expense policy EP-7 (Kestrel Ridge Outfitters, fictional)
  Acceptance scenarios approved by Renée Okafor, Controller, on March 22.

  Scenario: A line of exactly $500.00 needs approval and a receipt
    Given an expense line totaling $500.00
    When the employee submits it
    Then it requires manager approval
    And it requires a receipt

  Scenario: A line of exactly $75.00 needs neither
    Given an expense line totaling $75.00
    When the employee submits it
    Then it does not require manager approval
    And it does not require a receipt

  Scenario: A claim submitted on day 60 is on time
    Given an expense dated 2027-01-01
    When the employee submits it on 2027-03-02
    Then the claim is on time

  Scenario: A claim submitted on day 61 is late
    Given an expense dated 2027-01-01
    When the employee submits it on 2027-03-03
    Then the claim is late

  Scenario: A shared meal within the per-person limit
    Given a meal totaling $150.00 for 3 attendees on 2027-03-08
    When the employee submits it
    Then the meal is within the limit

  Scenario: A shared meal over the per-person limit
    Given a meal totaling $185.00 for 3 attendees on 2027-03-08
    When the employee submits it
    Then the meal is over the limit
