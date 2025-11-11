"""
Test calculations to verify the math is correct
"""

# Import calculation functions from app
import sys
sys.path.append('.')
from app import calculate_covering_queen, calculate_initial_balance, get_value_per_point, CONTRACTS

def test_covering_queen():
    """Test the Covering the Queen method (TRUE risk-free)"""
    print("=" * 60)
    print("TEST 1: Covering the Queen (TRUE Risk-Free)")
    print("=" * 60)

    # Example: 2 contracts NQ, 10 point stop, $20/point
    # Close 1 contract should need 10 points
    # Remaining: 1 contract × 10 pts × $20 = $200 risk
    # Profit from closing: 1 contract × 10 pts × $20 = $200
    # Result: Profit ($200) = Remaining Risk ($200) → RISK-FREE
    total_contracts = 2
    stop_loss = 10
    contracts_to_close = 1
    value_per_point = 20.00  # NQ value per point

    result = calculate_covering_queen(
        total_contracts, stop_loss, contracts_to_close, value_per_point, 0
    )

    remaining_contracts = total_contracts - contracts_to_close
    remaining_risk = remaining_contracts * stop_loss * value_per_point

    print(f"Position: {total_contracts} contracts × {stop_loss} pts × ${value_per_point}/pt")
    print(f"Close: {contracts_to_close} contract")
    print(f"Remaining: {remaining_contracts} contract × {stop_loss} pts = ${remaining_risk:.2f} risk")
    print(f"Expected: 10.0 points (to make ${remaining_risk:.2f})")
    print(f"Calculated: {result['points_base']} points")
    print(f"Profit at target: ${contracts_to_close * stop_loss * value_per_point:.2f}")
    print(f"✓ PASS" if result['points_base'] == 10.0 else f"✗ FAIL")
    print()

    return result['points_base'] == 10.0


def test_initial_balance():
    """Test the Initial Balance Coverage method (Full Recovery)"""
    print("=" * 60)
    print("TEST 2: Initial Balance Coverage (Full Recovery)")
    print("=" * 60)

    # Example: 2 contracts NQ, 10 point stop, $400 total risk
    # Close 1 contract should need 20 points to recover full $400
    total_contracts = 2
    stop_loss = 10
    contracts_to_close = 1
    value_per_point = 20.00  # NQ value per point

    # Total risk = 2 * 10 * $20 = $400
    total_risk = total_contracts * stop_loss * value_per_point

    result = calculate_initial_balance(
        total_contracts, stop_loss, contracts_to_close, value_per_point, 0
    )

    print(f"Position: {total_contracts} contracts × {stop_loss} pts × ${value_per_point}/pt")
    print(f"Total Risk: ${total_risk:.2f}")
    print(f"Close: {contracts_to_close} contract")
    print(f"Expected: 20.0 points (to recover ${total_risk:.2f})")
    print(f"Calculated: {result['points_base']} points")
    print(f"✓ PASS" if result['points_base'] == 20.0 else f"✗ FAIL")
    print()

    return result['points_base'] == 20.0


def test_covering_queen_mnq():
    """Test Covering the Queen with MNQ example"""
    print("=" * 60)
    print("TEST 3: Covering the Queen - MNQ Example")
    print("=" * 60)

    # 15 MNQ contracts, 6 point stop, $2/point
    # Close 5 contracts
    total_contracts = 15
    stop_loss = 6
    contracts_to_close = 5
    value_per_point = get_value_per_point('MNQ')  # Should be $2.00

    result = calculate_covering_queen(
        total_contracts, stop_loss, contracts_to_close, value_per_point, 0
    )

    remaining_contracts = total_contracts - contracts_to_close
    remaining_risk = remaining_contracts * stop_loss * value_per_point
    expected_points = remaining_risk / (contracts_to_close * value_per_point)

    print(f"Asset: MNQ")
    print(f"Value per Point: ${value_per_point:.2f}")
    print(f"Position: {total_contracts} contracts × {stop_loss} pts")
    print(f"Close: {contracts_to_close} contracts")
    print(f"Remaining: {remaining_contracts} contracts × {stop_loss} pts = ${remaining_risk:.2f} risk")
    print(f"Expected: {expected_points:.2f} points (${remaining_risk:.2f} / ({contracts_to_close} × ${value_per_point}))")
    print(f"Calculated: {result['points_base']} points")
    print(f"✓ PASS" if result['points_base'] == expected_points else f"✗ FAIL")
    print()

    return result['points_base'] == expected_points


def test_initial_balance_mnq():
    """Test Initial Balance Coverage with MNQ example"""
    print("=" * 60)
    print("TEST 4: Initial Balance Coverage - MNQ Example")
    print("=" * 60)

    # 15 MNQ contracts, 6 point stop, $180 risk
    # Close 5 contracts
    total_contracts = 15
    stop_loss = 6
    contracts_to_close = 5
    value_per_point = get_value_per_point('MNQ')  # Should be $2.00

    total_risk = total_contracts * stop_loss * value_per_point

    result = calculate_initial_balance(
        total_contracts, stop_loss, contracts_to_close, value_per_point, 0
    )

    expected_points = total_risk / (contracts_to_close * value_per_point)

    print(f"Asset: MNQ")
    print(f"Value per Point: ${value_per_point:.2f}")
    print(f"Position: {total_contracts} contracts × {stop_loss} pts")
    print(f"Total Risk: ${total_risk:.2f}")
    print(f"Close: {contracts_to_close} contracts")
    print(f"Expected: {expected_points:.2f} points (${total_risk:.2f} / ({contracts_to_close} × ${value_per_point}))")
    print(f"Calculated: {result['points_base']} points")
    print(f"✓ PASS" if result['points_base'] == expected_points else f"✗ FAIL")
    print()

    return result['points_base'] == expected_points


def test_cashflow():
    """Test cash flow calculations"""
    print("=" * 60)
    print("TEST 5: Cash Flow Feature")
    print("=" * 60)

    # 2 contracts NQ, 10 point stop, $400 risk, $50 cash flow
    # Initial Balance method
    total_contracts = 2
    stop_loss = 10
    contracts_to_close = 1
    value_per_point = 20.00  # NQ
    cash_flow = 50.00

    total_risk = total_contracts * stop_loss * value_per_point

    result = calculate_initial_balance(
        total_contracts, stop_loss, contracts_to_close, value_per_point, cash_flow
    )

    # Expected: ($400 + $50) / (1 × $20) = 22.5 points
    expected = (total_risk + cash_flow) / (contracts_to_close * value_per_point)

    print(f"Position: {total_contracts} contracts × {stop_loss} pts")
    print(f"Total Risk: ${total_risk:.2f}")
    print(f"Close: {contracts_to_close} contract")
    print(f"Cash Flow: ${cash_flow:.2f}")
    print(f"Expected: {expected:.2f} points")
    print(f"Calculated: {result['points_with_cashflow']} points")
    print(f"✓ PASS" if result['points_with_cashflow'] == expected else f"✗ FAIL")
    print()

    return result['points_with_cashflow'] == expected


def test_contract_specs():
    """Verify all contract specifications"""
    print("=" * 60)
    print("TEST 6: Contract Specifications")
    print("=" * 60)

    expected = {
        'ES': 50.00,   # $12.50 × 4 ticks
        'MES': 5.00,   # $1.25 × 4 ticks
        'NQ': 20.00,   # $5.00 × 4 ticks
        'MNQ': 2.00,   # $0.50 × 4 ticks
        'YM': 5.00,    # $5.00 × 1 tick
        'MYM': 0.50,   # $0.50 × 1 tick
    }

    all_pass = True
    for symbol, expected_value in expected.items():
        actual = get_value_per_point(symbol)
        status = "✓" if actual == expected_value else "✗"
        print(f"{status} {symbol}: ${actual:.2f} per point (expected ${expected_value:.2f})")
        if actual != expected_value:
            all_pass = False

    print()
    return all_pass


if __name__ == "__main__":
    print("\n🧪 RUNNING CALCULATION TESTS\n")

    tests = [
        test_covering_queen(),
        test_initial_balance(),
        test_covering_queen_mnq(),
        test_initial_balance_mnq(),
        test_cashflow(),
        test_contract_specs()
    ]

    print("=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"Tests Passed: {sum(tests)}/{len(tests)}")

    if all(tests):
        print("\n✅ ALL TESTS PASSED!")
    else:
        print("\n❌ SOME TESTS FAILED!")
        sys.exit(1)
