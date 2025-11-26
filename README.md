# Store Service

## 1. Feature Introduction
    1: CRUD (Create, Read, Update, Delete) operations for MCP Server and Agent, as well as online_offline management.
    2: CRUD management for user information.
   ![example](images/user.png)   
   
## 2.Quick Start
### 1. Copy config_template.yaml and rename it to config.yaml, then fill in your own configuration.
    Complete the database and S3 configuration information.
    URI format: postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}  
**Note**：Please create your own database first. When running for the first time, setting create_all to true will automatically create the required tables.

### 2. Install Dependencies
 1. Taking Anaconda as an example, enter the store-service directory in the terminal and create an environment named store-env with Python version 3.13:
    ```
    conda create -n store-env python=3.13 -y
    ```
 2. Activate the environment (the environment name is the same as when created)
    ```
    conda activate store-env
    ```
 3. Install dependencies using Alibaba Cloud mirror source
    ```
    pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/
    ```
    
### 3. Start the Service
```
python app.py --port 5003
```
### 4. After starting the service, you can log in to the URL: http://127.0.0.1:5003/docs# for API debugging
![example](images/store.png)    
    
    


    