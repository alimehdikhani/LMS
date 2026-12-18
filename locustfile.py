from locust import HttpUser , task, between

class BookApiUser(HttpUser):
    wait_time = between(1,3)

    @task
    def list_books(self):
        self.client.get('/blog/api/books/')

        @task
        def viewset_book_list(self):
            self.client.get('/blog/vievset/books/')

        @task
        def create_book(self):
            payload = {
                'title' : 'test book',
                'author' : 1

            }

            headers ={
                'Authorization' : 'bearer  "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzk3MjM3MDUwLCJpYXQiOjE3OTcxNTA2NTAsImp0aSI6IjQwYmUzODY2OTc2ZDRmYzhiY2M1OWUzZDQ2NmJmZGMxIiwidXNlcl9pZCI6IjQiLCJpZCI6NCwiZmlyc3RfbmFtZSI6ImFsaSIsImxhc3RfbmFtZSI6Im1laGRpa2hhbmkiLCJpc19zdGFmZiI6dHJ1ZSwicGhvbmUiOiIwOTM1NDQxMTI0MCJ9.KsIBz4R4pQHwp-dGcG_2TGoRdi2ijq1Z6G7gW_KUTAo",'
            }


            self.client.post(('/blog/vievset/books/'),json=payload,headers=headers)




