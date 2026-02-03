import boto3

# Configuration for our regions and their respective environment tags
regions = {
    'us-east-1': 'Dev',
    'us-west-1': 'Prod'
}

for region, env_type in regions.items():
    print(f"--- Processing Region: {region} ---")
    
    # Initialize client and resource for this specific region
    ec2_client = boto3.client('ec2', region_name=region)
    ec2_resource = boto3.resource('ec2', region_name=region)
    
    # Get all instances
    response = ec2_client.describe_instances()
    instance_ids = []
    
    for reservation in response['Reservations']:
        for instance in reservation['Instances']:
            instance_id = instance['InstanceId']
            state = instance['State']['Name']
            instance_ids.append(instance_id)
            print(f"Found {instance_id} in {state} state.")

    # Only attempt to tag if we actually found instances
    if instance_ids:
        ec2_resource.create_tags(
            Resources=instance_ids,
            Tags=[
                {
                    'Key': 'environment', # Literal 'Key'
                    'Value': env_type     # Literal 'Value'
                }
            ]
        )
        print(f"Successfully tagged {len(instance_ids)} instances as {env_type}.")
    else:
        print("No instances found to tag.")