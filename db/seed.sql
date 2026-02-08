PRAGMA foreign_keys = ON;

-- 10 books
INSERT INTO books (isbn, title, author, price, stock) VALUES
('000','Clean Code','Robert C. Martin',30,12),
('001','Clean Architecture','Robert C. Martin',32,7),
('002','The Pragmatic Programmer','Andrew Hunt',28,15),
('003','Designing Data-Intensive Applications','Martin Kleppmann',45,6),
('004','Effective Java','Joshua Bloch',40,9),
('005','Head First Design Patterns','Eric Freeman',35,8),
('006','The C Programming Language','Kernighan & Ritchie',25,5),
('007','Introduction to Algorithms','Thomas H. Cormen',60,4),
('008','Refactoring','Martin Fowler',38,10),
('009','Spring in Action','Craig Walls',34,7);

-- 6 customers
INSERT INTO customers (id, name, email) VALUES
(1,'Customer One','003noor.alabbadi@gmail.com'),
(2,'Customer Two','daniafaisal181@gmail.com'),
(3,'Customer Three','meralmatar2020@gmail.com'),
(4,'Customer One', 'noor.alabaddi003@gmail.com'),
(5,'Customer Two', 'zreqatsewar2003@gmail.com'),
(6,'Customer Three', 'yaraetom2111@gmail.com');

-- 4 orders
INSERT INTO orders (id, customer_id, status, created_at) VALUES
(1,1,'created','2026-02-01T10:00:00Z'),
(2,2,'created','2026-02-02T11:00:00Z'),
(3,3,'completed','2026-02-03T12:00:00Z'),
(4,4,'created','2026-02-04T13:00:00Z');

INSERT INTO order_items (order_id, isbn, qty, price_each) VALUES
(1,'000',2,30),
(2,'002',1,28),
(3,'006',1,25),
(4,'004',3,40);