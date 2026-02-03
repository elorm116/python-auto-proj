import boto3
import schedule
import time
from operator import itemgetter

ec2_client = boto3.client('ec2', region_name='us-east-1')

def cleanup_old_snapshots():
    # 1. Get all snapshots owned by 'self'
    snapshots = ec2_client.describe_snapshots(OwnerIds=['self'])['Snapshots']
    
    # 2. Group snapshots by Volume ID using a dictionary
    volume_groups = {}
    for snap in snapshots:
        vol_id = snap['VolumeId']
        if vol_id not in volume_groups:
            volume_groups[vol_id] = []
        volume_groups[vol_id].append(snap)
    
    # 3. Process each volume's group individually
    for vol_id, snap_list in volume_groups.items():
        # Sort this specific volume's snapshots by time
        sorted_snaps = sorted(snap_list, key=itemgetter('StartTime'), reverse=True)
        
        # 4. If more than 2, delete the extras
        if len(sorted_snaps) > 2:
            for snapshot in sorted_snaps[2:]:
                snap_id = snapshot['SnapshotId']
                print(f"Deleting old snapshot {snap_id} for volume {vol_id}")
                try:
                    ec2_client.delete_snapshot(SnapshotId=snap_id)
                except Exception as e:
                    # Catch cases where snapshot is being used by an AMI
                    print(f"Skipped {snap_id}: {e}")

# Schedule for Sunday at 1:00 AM
schedule.every().sunday.at("01:00").do(cleanup_old_snapshots)

print("Snapshot cleanup service is active...")
while True:
    schedule.run_pending()
    time.sleep(1)