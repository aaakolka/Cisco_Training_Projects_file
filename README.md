# Cisco Training Projects

Each folder contains a separate application or exercise:

| Folder | Application |
| --- | --- |
| [Device_Management_API](./Device_Management_API) | FastAPI device and alert management with in-memory storage |
| [Order_Management_API](./Order_Management_API) | FastAPI item and order management with in-memory storage |
| [NetPulse](./NetPulse) | FastAPI device monitoring with SQLite and a React dashboard |
| [LabOne_NetPulse](./LabOne_NetPulse) | Django device inventory and administration |
| [employee_management](./employee_management) | Employee management API and React frontend |
| [Employee_CRUD_Basic_Auth_API](./Employee_CRUD_Basic_Auth_API) | Employee CRUD API with HTTP Basic authentication and MySQL |
| [Product_Order_Microservices](./Product_Order_Microservices) | Product and order services, API gateway, and React frontend |
| [FastAPI_TiDB_Connection_Check](./FastAPI_TiDB_Connection_Check) | FastAPI and TiDB connection-check example |
| [Food_Discovery_App](./Food_Discovery_App) | Food discovery frontend with a local account API |

Run commands from the relevant project directory. In particular, the Python
projects have separate `app` packages and dependencies; run their tests from
their own directories rather than collecting all tests from this root.
