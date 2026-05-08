import json
import os
import sys
import pandas as pd
import great_expectations as gx
import great_expectations.expectations as gxe

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from datalake.hdfs_client import get_hdfs_client

def run_data_quality_checks():
    print("==================================================")
    print(" STARTING DATA QUALITY CHECKS (GREAT EXPECTATIONS 1.x)")
    print("==================================================")
    
    client = get_hdfs_client()
    bronze_dir = "/datalake/bronze"
    
    try:
        files = client.list(bronze_dir)
        if not files:
            print("No files found in Bronze layer.")
            return

        all_articles = []
        for filename in files:
            if not filename.endswith('.json'):
                continue
            with client.read(f"{bronze_dir}/{filename}", encoding='utf-8') as reader:
                all_articles.extend(json.load(reader))
                
        if not all_articles:
            print("No data to validate.")
            return
            
        # Load into Pandas
        df = pd.DataFrame(all_articles)
        
        # Pre-process NaNs for text length checks to avoid Python errors
        df['contenu'] = df['contenu'].fillna('')
        df['titre'] = df['titre'].fillna('')
        df['date_publication'] = df['date_publication'].fillna('')
        df['url'] = df['url'].fillna('')
        
        print(f"Analyzing {len(df)} raw articles from Bronze layer...\n")
        
        # Setup Great Expectations Context (V1 API)
        context = gx.get_context(mode="ephemeral")
        data_source = context.data_sources.add_pandas("pandas_source")
        data_asset = data_source.add_dataframe_asset("articles_asset")
        batch_def = data_asset.add_batch_definition_whole_dataframe("whole_dataframe")
        batch = batch_def.get_batch(batch_parameters={"dataframe": df})
        
        # Define Expectations matching the Professor's Dimensions
        suite = gx.ExpectationSuite(name="bronze_suite")
        
        # 1. Complétude (Completeness)
        suite.add_expectation(gxe.ExpectColumnValueLengthsToBeBetween(column="titre", min_value=3))
        suite.add_expectation(gxe.ExpectColumnValueLengthsToBeBetween(column="date_publication", min_value=5))
        
        # 2. Validité (Validity)
        suite.add_expectation(gxe.ExpectColumnValuesToMatchRegex(column="url", regex=r"^https?://"))
        
        # 3. Cohérence (Consistency)
        suite.add_expectation(gxe.ExpectColumnValueLengthsToBeBetween(column="contenu", min_value=100))
        
        # Run Validation
        validation_result = batch.validate(suite)
        
        # Print Results beautifully
        for result in validation_result.results:
            exp_type = result.expectation_config.type
            column = result.expectation_config.kwargs.get("column", "unknown")
            success = "[PASSED]" if result.success else "[FAILED]"
            unexpected = result.result.get("unexpected_count", 0)
            total = result.result.get("element_count", 0)
            
            print(f"[{column.upper()}] {exp_type}: {success}")
            if not result.success:
                print(f"    -> {unexpected} out of {total} articles failed this check.")
        
        print("\n==================================================")
        print("[END] DATA QUALITY CHECKS COMPLETE")
        print("==================================================")
        
    except Exception as e:
        print(f"[QUALITY Error] {e}")

if __name__ == "__main__":
    run_data_quality_checks()
