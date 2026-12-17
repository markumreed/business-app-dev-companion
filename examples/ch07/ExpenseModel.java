// Kestrel Ridge Outfitters (fictional): the same model in Java 21.
// Run: java ExpenseModel.java
import java.math.BigDecimal;

public class ExpenseModel {

    // A record: immutable data with generated constructor, accessors, equals, toString.
    record Expense(String expenseId, String category, BigDecimal amount, BigDecimal tax,
                   BigDecimal tip) {
        BigDecimal totalPaid() {
            return amount.add(tax).add(tip);
        }
    }

    // The single owner of the EP-7 limits.
    record ExpensePolicy(String version, BigDecimal approvalLimit,
                         BigDecimal receiptLimit) {
        boolean requiresApproval(Expense e) {
            return e.totalPaid().compareTo(approvalLimit) >= 0;   // 7.2 inclusive
        }

        boolean requiresReceipt(Expense e) {
            return e.totalPaid().compareTo(receiptLimit) > 0;     // 7.3 exclusive
        }
    }

    public static void main(String[] args) {
        var policy = new ExpensePolicy("EP-7 rev. 2027-03-22",
                new BigDecimal("500.00"), new BigDecimal("75.00"));
        var zero = new BigDecimal("0.00");
        var hotel = new Expense("X-0301", "lodging",
                new BigDecimal("462.00"), new BigDecimal("38.00"), zero);
        var taxi = new Expense("X-0302", "ground_transport",
                new BigDecimal("41.25"), zero, zero);
        for (var line : new Expense[] {hotel, taxi}) {
            System.out.println(line.expenseId() + " total " + line.totalPaid()
                + ": approval " + policy.requiresApproval(line)
                + ", receipt " + policy.requiresReceipt(line));
        }
    }
}
