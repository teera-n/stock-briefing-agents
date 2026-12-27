def analyze_migration_risk(components):
    results = []
    for comp in components:
        name = comp.get('name', 'unknown')
        complexity = comp.get('complexity_score', 0.0)
        ffi_count = comp.get('ffi_boundaries', 0)
        risk_score = (complexity * 1.5) + (ffi_count * 2.0)
        status = 'HIGH_RISK' if risk_score > 10.0 else 'STABLE'
        results.append({'name': name, 'risk_score': risk_score, 'status': status})
    return results

def filter_safe_components(components):
    return [c for c in components if c.get('complexity_score', 0.0) < 5.0]
