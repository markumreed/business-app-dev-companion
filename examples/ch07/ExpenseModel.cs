// Kestrel Ridge Outfitters (fictional): the same model in C# (.NET 10).
// Run: dotnet run ExpenseModel.cs

var policy = new ExpensePolicy("EP-7 rev. 2027-03-22", 500.00m, 75.00m);
var hotel = new Expense("X-0301", "lodging", 462.00m, Tax: 38.00m);
var taxi = new Expense("X-0302", "ground_transport", 41.25m);

foreach (var line in new[] { hotel, taxi })
{
    Console.WriteLine($"{line.ExpenseId} total {line.TotalPaid}: " +
        $"approval {policy.RequiresApproval(line)}, " +
        $"receipt {policy.RequiresReceipt(line)}");
}

// A record: immutable data with value equality. decimal is C#'s base-10 type for money.
record Expense(string ExpenseId, string Category, decimal Amount,
               decimal Tax = 0.00m, decimal Tip = 0.00m)
{
    public decimal TotalPaid => Amount + Tax + Tip;
}

// The single owner of the EP-7 limits.
record ExpensePolicy(string Version, decimal ApprovalLimit, decimal ReceiptLimit)
{
    // 7.2 inclusive
    public bool RequiresApproval(Expense e) => e.TotalPaid >= ApprovalLimit;
    // 7.3 exclusive
    public bool RequiresReceipt(Expense e) => e.TotalPaid > ReceiptLimit;
}
