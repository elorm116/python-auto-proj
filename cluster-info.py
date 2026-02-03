import boto3
import schedule
import time

def audit_eks():
    eks_client = boto3.client('eks')
    clusters = eks_client.list_clusters()
    
    for cluster in clusters['clusters']:
        response = eks_client.describe_cluster(name=cluster)
        data = response['cluster']
        print(f"Cluster: {data['name']} | Status: {data['status']} | Version: {data['version']}")

# Schedule the function to run every 10 minutes
schedule.every(10).minutes.do(audit_eks)

print("EKS Monitor Started...")
while True:
    schedule.run_pending()
    time.sleep(1)