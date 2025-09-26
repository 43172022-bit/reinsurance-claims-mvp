import argparse
from pathlib import Path

from ingest import DocumentIngestor
from harmonize import ClaimHarmonizer
from dedupe import ClaimDeduplicator
from validate import ClaimValidator
from supervisor import SupervisorConsole
from output import OutputGenerator


def main():
    parser = argparse.ArgumentParser(description='Reinsurance Claims Processing')
    parser.add_argument('--input', type=str, required=True, help='Input directory')
    parser.add_argument('--output', type=str, default='output', help='Output directory')
    parser.add_argument('--skip-supervisor', action='store_true', help='Skip supervisor review')
    parser.add_argument('--dashboard', action='store_true', help='Launch dashboard')
    
    args = parser.parse_args()
    
    if args.dashboard:
        launch_dashboard()
        return
    
    try:
        ingestor = DocumentIngestor()
        documents = ingestor.load_sources(args.input)
        
        if not documents:
            return
        
        harmonizer = ClaimHarmonizer()
        unified_records = harmonizer.to_unified_records(documents)
        
        deduplicator = ClaimDeduplicator()
        canonical_records = deduplicator.group_and_canonicalize(unified_records)
        
        deduplicator = ClaimDeduplicator()
        canonical_records = deduplicator.group_and_canonicalize(unified_records)
        
        validator = ClaimValidator()
        validation_results = validator.run_all_checks(canonical_records)
        
        needs_supervisor = len([r for r in validation_results if r['requires_supervisor_review']])
        
        if needs_supervisor > 0 and not args.skip_supervisor:
            supervisor = SupervisorConsole()
            validation_results = supervisor.review_and_commit(validation_results)
        elif args.skip_supervisor:
            for result in validation_results:
                if result['requires_supervisor_review']:
                    result.update({
                        'action': 'AUTO_APPROVED',
                        'final_status': 'APPROVED',
                        'supervisor_notes': 'Auto-approved'
                    })
        
        generator = OutputGenerator(args.output)
        for result in validation_results:
            generator.save_outputs(result)
        generator.generate_batch_summary(validation_results)
        
    except Exception as e:
        print(f"Error: {e}")


def launch_dashboard():
    try:
        import streamlit.web.cli as stcli
        import sys
        
        dashboard_path = Path(__file__).parent / "dashboard.py"
        sys.argv = ["streamlit", "run", str(dashboard_path)]
        stcli.main()
        
    except ImportError:
        print("Streamlit not installed. Install with: pip install streamlit")
    except Exception as e:
        print(f"Error launching dashboard: {e}")


if __name__ == "__main__":
    main()