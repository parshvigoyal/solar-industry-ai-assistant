def calc_financials(capacity_kwp,
                    specific_yield,
                    elec_cost_per_kwh,
                    system_cost_per_watt,
                    degradation=0.005,
                    lifetime_years=25):
    """
    Energy and money for a rooftop system, all derived from one capacity.

    Args:
        capacity_kwp: installed DC capacity (from the panel layout)
        specific_yield: kWh per kWp per year (PVGIS, losses included)
        elec_cost_per_kwh: tariff in ₹/kWh
        system_cost_per_watt: installed cost in ₹/Wp
        degradation: yearly loss of panel output (0.5% is typical)
        lifetime_years: period for lifetime savings
    """
    annual_kwh = capacity_kwp * specific_yield
    total_cost = capacity_kwp * 1000 * system_cost_per_watt
    annual_savings = annual_kwh * elec_cost_per_kwh

    yearly = [annual_savings * (1 - degradation) ** y
              for y in range(lifetime_years)]
    cumulative, payback_years = 0.0, float("inf")
    for year, saving in enumerate(yearly, start=1):
        if saving <= 0:
            break
        if cumulative + saving >= total_cost:
            payback_years = year - 1 + (total_cost - cumulative) / saving
            break
        cumulative += saving

    return {
        "annual_kwh": annual_kwh,
        "total_cost": total_cost,
        "annual_savings": annual_savings,
        "payback_years": payback_years,
        "lifetime_savings": sum(yearly),
        "yearly_savings": yearly,
    }
