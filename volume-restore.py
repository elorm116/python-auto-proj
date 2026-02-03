import boto3
from operator import itemgetter

region = "us-east-1" # Replace with your desired region
instance_id = "i-04f01be7a765eaf7e" # Replace with your instance ID
target_device = "/dev/xvdb" # Desired device name for attachment

ec2_client = boto3.client('ec2', region_name=region)
ec2_resource = boto3.resource('ec2', region_name=region)

# 1. Get Instance Details (to find AZ and current volume)
instance = ec2_resource.Instance(instance_id)
current_az = instance.placement['AvailabilityZone']

# 2. Find the volume currently attached (for filtering snapshots)
volumes = ec2_client.describe_volumes(
    Filters=[{'Name': 'attachment.instance-id', 'Values': [instance_id]}]
)

if not volumes['Volumes']:
    print("No volumes found for this instance.")
    exit()

instance_volume = volumes['Volumes'][0]

# 3. Get the latest snapshot of that volume
snapshots = ec2_client.describe_snapshots(
    OwnerIds=['self'],
    Filters=[{'Name': 'volume-id', 'Values': [instance_volume['VolumeId']]}]
)

if not snapshots['Snapshots']:
    print("No snapshots found for this volume.")
    exit()

latest_snapshot = sorted(snapshots['Snapshots'], key=itemgetter('StartTime'), reverse=True)[0]

# 4. Create new volume in the CORRECT AZ
new_volume = ec2_client.create_volume(
    SnapshotId=latest_snapshot['SnapshotId'],
    AvailabilityZone=current_az,  # Dynamic AZ
    TagSpecifications=[{
        'ResourceType': 'volume',
        'Tags': [{'Key': 'Name', 'Value': 'restored-prod-disk'}]
    }]
)

# 5. Use a Waiter instead of a while loop
print(f"Waiting for volume {new_volume['VolumeId']} to become available...")
waiter = ec2_client.get_waiter('volume_available')
waiter.wait(VolumeIds=[new_volume['VolumeId']])

# 6. Attach to the instance
print(f"Attaching to {instance_id} at {target_device}...")
instance.attach_volume(
    VolumeId=new_volume['VolumeId'],
    Device=target_device
)

print("Restoration and Attachment Successful!")