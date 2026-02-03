import boto3
import schedule
ec2_client = boto3.client('ec2')
ec2_resource = boto3.resource('ec2')

# This code retrieves and prints information about all EC2 instances in the AWS account.
response = ec2_client.describe_instances()
print(response)


def check_instance_status():
    instance_status = ec2_client.describe_instance_status(IncludeAllInstances=True)
    for status in instance_status['InstanceStatuses']:
        print(f"Instance {status['InstanceId']} status is {status['SystemStatus']['Status']} and system status is {status['InstanceStatus']['Status']}")
    print("--------------------------------------------\n")
schedule.every(5).minutes.do(check_instance_status)
while True:
    schedule.run_pending()


# response = ec2_client.describe_vpcs()
# print(response)
# # This code retrieves and prints information about all VPCs in the AWS account.

# for vpc in response['Vpcs']:
#     print(f"VPC ID: {vpc['VpcId']}, State: {vpc['State']}, CIDR Block: {vpc['CidrBlock']}")


# # Creating a new VPC
# new_vpc = ec2_resource.create_vpc(CidrBlock='10.0.0.0/16')
# new_vpc.create_tags(Tags=[{"Key": "Name", "Value": "MyNewVPC"}])

# # Creating Subnet 1
# subnet1 = new_vpc.create_subnet(CidrBlock='10.0.1.0/24')
# subnet1.create_tags(Tags=[{"Key": "Name", "Value": "Public-Subnet-1"}])

# # Creating Subnet 2
# subnet2 = new_vpc.create_subnet(CidrBlock='10.0.2.0/24')
# subnet2.create_tags(Tags=[{"Key": "Name", "Value": "Private-Subnet-2"}])

# print(f"Created VPC with ID: {new_vpc.id}")
# print(f"Created Subnet 1 with ID: {subnet1.id}")
# print(f"Created Subnet 2 with ID: {subnet2.id}")
