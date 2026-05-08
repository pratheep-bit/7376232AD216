Notification System Design

Stage 1

The notification system sends notifications to students about placements, events and results. Students can look at these notifications mark them as read and get updates in time. The main application programming interfaces are

* GET notifications
* PATCH mark as read
* GET count
* POST create notification

Stage 2

I think PostgreSQL is a good choice for this because the notification data is structured and easy to manage. It is simple to filter notifications by student, type and date. The main fields in the table are

* id
* student_id
* type
* message
* is_read

Stage 3

To get the notifications that have not been read the notification system uses this query:

SELECT * FROM notifications
WHERE student_id = '1042'
AND is_read = false;

But this query can be slow if there is a lot of data. Adding an index on student_id and is_read makes it faster.

Stage 4

To make the notification system faster it is an idea to

* use Redis cache
* use pagination
* load only 20 notifications at a time
* use read replicas for scaling

This helps reduce the load on the database.

Stage 5

Sending notifications one by one is a process. A better way to do it is to

1. Save notifications, in the database
2. Push jobs to a queue
3. Have workers process them in parallel

This makes the notification system faster and more reliable.

Stage 6

The important notifications should appear first. For example the priority can be

* Placement = High
* Result =Medium
* Event = Low

The notifications can be sorted by priority. The latest time they were sent. The notification system can use this to make sure students see the important notifications first.