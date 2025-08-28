# Follow-up Questions

## How would you deploy this LLM response generation component over AWS?

I’d deploy it with a focus on scalability and simplicity:

- **Compute & Containers:** Package the app in Docker and run it on **ECS with Fargate**, so it scales automatically without managing servers. Use **API Gateway** as the entry point.  
- **Config & Secrets:** Store API keys in **Secrets Manager** and app configs in **Parameter Store** for security and clean management.  
- **State & Memory:** Use **DynamoDB** to keep session history and context, since it’s fast and fits key-value style storage.  
- **Networking & Security:** Run everything inside a **VPC** with security groups. Add **ALB** for high availability and **WAF** for extra protection.  
- **CI/CD:** Set up **CodePipeline + CodeBuild** to deploy automatically from GitHub.  

This setup can start small but grow easily as traffic increases. Perfect for a chatbot that may handle a handful or hundreds of conversations.

---

## How would you monitor and evaluate its performance when it's in production?

Monitoring is key to both reliability and user experience. I’d do it like this:

- **Logs & Metrics:** Use **CloudWatch Logs** for full trace of conversations and errors. Add custom metrics for response time, completion rate, and API usage.  
- **KPIs:**  
  - Response latency (target <3s)  
  - Conversation success rate  
  - API error rate (ours + OpenAI)  
  - Cost per interaction  
- **Alerts:** Configure **CloudWatch Alarms** with **SNS** to notify via Slack/email if failures, high latency, or unusual costs appear.  
- **User Tracking:** Check where users drop off, how many are new vs. returning, and which paths are most common.  
- **Cost Control:** Monitor token usage and set alerts with **AWS Budgets** to avoid overspending.  
- **Health Checks:** Use **Route 53** for availability checks, and fall back to a friendly error if the LLM is down.  


