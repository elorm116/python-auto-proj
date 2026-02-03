import boto3
import schedule
import time

ec2_client = boto3.client('ec2', region_name='us-east-1')

def backup_volumes():
    print("Checking for volumes to back up...")
    volumes = ec2_client.describe_volumes()
    
    for volume in volumes['Volumes']:
        try:
            snapshot = ec2_client.create_snapshot(
                VolumeId=volume['VolumeId'],
                Description=f"Scheduled backup"
            )
            print(f"Snapshot {snapshot['SnapshotId']} started for {volume['VolumeId']}")
        except Exception as e:
            print(f"Failed to create snapshot for {volume['VolumeId']}: {e}")
        
schedule.every().day.at("00:00").do(backup_volumes)

while True:
    schedule.run_pending()
    time.sleep(1) # Prevents the CPU from hitting 100% usage while waiting