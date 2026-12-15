# FloriClock 🌷

**A full-stack digital Dutch auction platform for the flower industry.**

FloriClock is a student team project developed as a digital flower auction platform for **jem-id**. The application brings together growers, buyers and auctioneers in a role-based system for managing products, running auctions and placing orders.

[**Source code**](https://github.com/SebEmmen/FH-Digitale-veilingklok) · [**Frontend deployment**](https://veilingklok-frontendklas1groep2-hvcmg3eua4fhgqft.germanywestcentral-01.azurewebsites.net) · [**API documentation**](https://backendgroep2klas1-ctckb9acgvcwb2aj.germanywestcentral-01.azurewebsites.net/swagger/index.html)

> **Deployment note:** The hosted links were used for this project but may no longer be active. This README describes the source code; it does not guarantee that the deployed services are currently available.

## Overview

The project models a Dutch flower auction, where prices decrease until a buyer makes a purchase. It contains separate interfaces and API endpoints for the different people involved in an auction:

- **Growers (`kweker`)** — manage products and view orders.
- **Buyers (`koper`)** — browse products and auctions and view their orders.
- **Auctioneers (`veilingmeester`)** — manage auction clocks and auction products.
- **Administrators** — access an administration dashboard.

The system also includes account registration and login, protected routes, and real-time auction communication.

## Tech stack

| Layer | Technologies |
| --- | --- |
| Frontend | React, TypeScript, React Router, Bootstrap, Tailwind CSS |
| Backend | C#, ASP.NET Core Web API, .NET 9 |
| Real-time communication | ASP.NET Core SignalR |
| Database | Microsoft SQL Server, Entity Framework Core |
| Authentication | ASP.NET Core Identity, JWT bearer authentication |
| Testing | xUnit, EF Core InMemory, React Testing Library |
| Deployment | Azure-hosted frontend and backend (project deployments) |

## Architecture

```text
FrontendWeb/                  React + TypeScript web application
  src/pages/                 Buyer, grower, auctioneer and admin views
  src/components/            Shared UI components
  src/controllers/           Frontend API interaction

BackendAPI/                   .NET solution
  API/                       HTTP endpoints, configuration and app startup
  Application/               Use cases, services and DTOs
  Domain/                    Entities, interfaces and value objects
  Infrastructure/            SQL Server persistence, authentication and SignalR
  Test/                      Backend automated tests

Instructions_DataBase.md     Additional database setup notes
```

The backend separates HTTP controllers, application logic, domain models and infrastructure. The frontend communicates with the REST API and uses SignalR for real-time updates.

## Run locally

### Prerequisites

- .NET **9 SDK**
- Node.js and npm
- Microsoft SQL Server or SQL Server LocalDB
- EF Core CLI tools (`dotnet-ef`) if you need to run database migrations

### 1. Clone the repository

```bash
git clone https://github.com/SebEmmen/FH-Digitale-veilingklok.git
cd FH-Digitale-veilingklok
```

### 2. Configure the database

The API reads its SQL Server connection from the `ConnectionStrings:DefaultConnection` setting. **Do not commit passwords or production connection strings.** Configure your own local connection using ASP.NET Core User Secrets, environment variables or another secure local configuration method.

For example, from `BackendAPI/API`:

```bash
dotnet user-secrets init
dotnet user-secrets set "ConnectionStrings:DefaultConnection" "Server=(localdb)\\MSSQLLocalDB;Database=VeilingKlokDB;Trusted_Connection=True;TrustServerCertificate=True"
```

If migrations need to be applied, from `BackendAPI` run:

```bash
dotnet ef database update --project Infrastructure --startup-project API
```

See [database instructions](Instructions_DataBase.md) for additional background.

### 3. Start the backend

From `BackendAPI`:

```bash
dotnet run --project API
```

The repository's HTTP development profile uses `http://localhost:5219`. API documentation is configured through Swagger; its exact local route and availability depend on the running configuration.

### 4. Start the frontend

Open a second terminal and run:

```bash
cd FrontendWeb
npm install
npm start
```

The frontend starts at `http://localhost:3000`. For local development, set `REACT_APP_API_BASE_URL=http://localhost:5219` in `FrontendWeb/.env.development`.

> Local setup has been inferred from the repository configuration and **has not been tested end-to-end**. Additional environment-specific configuration or test data may be needed.

## Run tests

From `BackendAPI`:

```bash
dotnet test BackendAPI.sln
```

From `FrontendWeb`:

```bash
npm test
```

These are the test commands supported by the project configuration; the current test pass rate has not been verified.

## Development and learning

This was developed collaboratively as a software engineering project. It provided practical experience with:

- Connecting a React/TypeScript interface to a C# REST API.
- Structuring a backend across domain, application and infrastructure layers.
- Working with relational data using Entity Framework Core and SQL Server.
- Building role-specific functionality and authentication flows.
- Integrating real-time communication with SignalR.
- Collaborating through Git and GitHub.

## Team and contributions

FloriClock is a **group project**. Credit for the full application belongs to the project team and its contributors; individual implementations should be attributed based on the commit history and team records.

- [View repository contributors](https://github.com/SebEmmen/FH-Digitale-veilingklok/graphs/contributors)
- [View commit history](https://github.com/SebEmmen/FH-Digitale-veilingklok/commits/main/)

## Project status

Academic project / demonstration. Public cloud deployments may be unavailable, and the repository is not presented as a production-ready commercial auction system.

---

**Repository:** [SebEmmen/FH-Digitale-veilingklok](https://github.com/SebEmmen/FH-Digitale-veilingklok)
