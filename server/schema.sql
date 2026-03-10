-- =============================================
-- ELEGANZA — Complete E-Commerce Database Schema
-- =============================================

-- Users table with authentication
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name TEXT DEFAULT '',
    phone TEXT DEFAULT '',
    address TEXT DEFAULT '',
    role TEXT DEFAULT 'customer' CHECK(role IN ('customer', 'admin')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Product categories
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    slug TEXT NOT NULL UNIQUE,
    description TEXT DEFAULT ''
);

-- Products with sizes
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    slug TEXT NOT NULL UNIQUE,
    description TEXT,
    price REAL NOT NULL,
    image_url TEXT,
    stock INTEGER DEFAULT 0,
    sizes TEXT DEFAULT 'S,M,L,XL,XXL',
    featured INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(id)
);

-- Product reviews and ratings
CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    rating INTEGER NOT NULL CHECK(rating >= 1 AND rating <= 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Wishlist
CREATE TABLE IF NOT EXISTS wishlist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (product_id) REFERENCES products(id),
    UNIQUE(user_id, product_id)
);

-- Orders
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    total_amount REAL NOT NULL,
    discount_amount REAL DEFAULT 0,
    coupon_code TEXT DEFAULT '',
    status TEXT DEFAULT 'pending' CHECK(status IN ('pending','confirmed','shipped','delivered','cancelled')),
    shipping_name TEXT,
    shipping_email TEXT,
    shipping_phone TEXT,
    shipping_address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Order items
CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    size TEXT DEFAULT 'M',
    price REAL NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- Coupons
CREATE TABLE IF NOT EXISTS coupons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    discount_percent REAL NOT NULL,
    min_order REAL DEFAULT 0,
    max_uses INTEGER DEFAULT 100,
    used_count INTEGER DEFAULT 0,
    active INTEGER DEFAULT 1,
    expires_at TEXT
);

-- Contact messages
CREATE TABLE IF NOT EXISTS contact_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    subject TEXT NOT NULL,
    message TEXT NOT NULL,
    read_status INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =============================================
-- INITIAL DATA
-- =============================================

INSERT INTO categories (name, slug, description) VALUES
('Men Formal', 'men-formal', 'Premium formal wear for men including suits, shirts, shoes, and accessories'),
('Women Formal', 'women-formal', 'Elegant formal wear for women including gowns, dresses, jewelry, and accessories');

-- =============================================
-- MEN'S FORMAL WEAR (category_id = 1) — 20 Products
-- =============================================
INSERT INTO products (category_id, name, slug, description, price, image_url, stock, sizes, featured) VALUES
(1, 'Classic Black Tuxedo', 'classic-black-tuxedo',
 'Premium wool blend tuxedo with satin peak lapels. Perfect for black-tie events, galas, and formal dinners. Features a single-breasted design, satin-covered buttons, and a tailored slim fit. Dry clean only.',
 299.99, 'https://images.pexels.com/photos/1342609/pexels-photo-1342609.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 50, 'S,M,L,XL,XXL', 1),

(1, 'Navy Blue Business Suit', 'navy-blue-suit',
 'Tailored fit navy blue suit suitable for office and formal gatherings. Made from premium Italian wool with a modern slim silhouette. Includes matching flat-front trousers. Perfect for boardroom meetings.',
 249.99, 'https://images.pexels.com/photos/1043474/pexels-photo-1043474.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 30, 'S,M,L,XL,XXL', 1),

(1, 'White Dress Shirt', 'white-dress-shirt',
 'Crisp cotton dress shirt with French cuffs and a spread collar. Made from 100% Egyptian cotton with a smooth poplin weave. Features mother-of-pearl buttons and a regular fit.',
 59.99, 'https://images.pexels.com/photos/297933/pexels-photo-297933.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 100, 'S,M,L,XL,XXL', 0),

(1, 'Charcoal Grey Suit', 'charcoal-grey-suit',
 'Sophisticated charcoal grey two-piece suit crafted from fine merino wool. Features a notch lapel, two-button closure, and pick-stitched detailing. A versatile staple for weddings and formal dinners.',
 279.99, 'https://images.pexels.com/photos/1300550/pexels-photo-1300550.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 35, 'S,M,L,XL,XXL', 1),

(1, 'Black Formal Vest', 'black-formal-vest',
 'Classic black formal waistcoat with a satin back panel. Five-button front with adjustable back strap for a perfect fit. Ideal layered under a tuxedo jacket or worn solo for a semi-formal look.',
 69.99, 'https://images.pexels.com/photos/2897531/pexels-photo-2897531.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 60, 'S,M,L,XL', 0),

(1, 'Silk Bow Tie', 'silk-bow-tie',
 'Hand-crafted pure silk bow tie in classic black. Pre-tied butterfly style with an adjustable neck strap. The quintessential accessory for tuxedos and black-tie dress codes.',
 34.99, 'https://images.pexels.com/photos/45055/pexels-photo-45055.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 80, 'One Size', 0),

(1, 'Black Oxford Shoes', 'black-oxford-shoes',
 'Premium calfskin leather Oxford shoes with a cap-toe design. Hand-stitched Goodyear welt construction ensures durability. Features a leather sole and cushioned insole.',
 189.99, 'https://images.pexels.com/photos/298863/pexels-photo-298863.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 45, '7,8,9,10,11,12', 1),

(1, 'Silver Cufflinks Set', 'silver-cufflinks-set',
 'Sterling silver cufflinks with a brushed matte finish. Elegant bullet-back closure for easy fastening. Presented in a premium gift box. The perfect finishing touch for French cuff shirts.',
 49.99, 'https://images.pexels.com/photos/2783873/pexels-photo-2783873.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 70, 'One Size', 0),

(1, 'Pinstripe Suit', 'pinstripe-suit',
 'Timeless navy pinstripe suit in lightweight wool blend. Features subtle chalk stripes, a two-button single-breasted jacket, and matching flat-front trousers. Power dressing essential.',
 319.99, 'https://images.pexels.com/photos/3760514/pexels-photo-3760514.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 25, 'S,M,L,XL,XXL', 0),

(1, 'Burgundy Blazer', 'burgundy-blazer',
 'Rich burgundy blazer crafted from velvet-touch cotton blend. Features gold-tone buttons, a notch lapel, and chest welt pocket. Perfect for holiday parties, dinner dates, and smart-casual events.',
 159.99, 'https://images.pexels.com/photos/1024960/pexels-photo-1024960.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 40, 'S,M,L,XL', 0),

(1, 'Black Formal Trousers', 'black-formal-trousers',
 'Slim-fit black formal trousers with a flat-front design. Made from a wool-polyester blend with a subtle sheen. Features a hook-and-bar closure, slash pockets, and a tailored crease.',
 79.99, 'https://images.pexels.com/photos/1813947/pexels-photo-1813947.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 90, '28,30,32,34,36,38', 0),

(1, 'Light Blue Dress Shirt', 'light-blue-dress-shirt',
 'Premium light blue dress shirt with a semi-spread collar. Made from 100% Supima cotton with wrinkle-resistant treatment. Ideal for office or paired with a blazer for a polished look.',
 64.99, 'https://images.pexels.com/photos/1144834/pexels-photo-1144834.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 85, 'S,M,L,XL,XXL', 0),

(1, 'Double-Breasted Suit', 'double-breasted-suit',
 'Statement-making double-breasted suit in midnight blue. Six-button front with peak lapels for a commanding silhouette. Crafted from Italian super 120s wool for the modern gentleman.',
 349.99, 'https://images.pexels.com/photos/2955375/pexels-photo-2955375.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 20, 'S,M,L,XL', 1),

(1, 'Formal Suspenders', 'formal-suspenders',
 'Classic Y-back suspenders in black with polished silver clips. Made from elastic grosgrain ribbon for comfort and stretch. Width: 35mm. A sophisticated alternative to belts.',
 29.99, 'https://images.pexels.com/photos/6626903/pexels-photo-6626903.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 55, 'One Size', 0),

(1, 'Silk Pocket Square Set', 'silk-pocket-square-set',
 'Set of 3 pure silk pocket squares in classic white, burgundy paisley, and navy polka dot. Hand-rolled edges for a premium finish. Elevate any suit jacket.',
 39.99, 'https://images.pexels.com/photos/3775120/pexels-photo-3775120.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 65, 'One Size', 0),

(1, 'Black Leather Belt', 'black-leather-belt',
 'Full-grain Italian leather belt with a polished silver buckle. Width: 32mm. Features a clean, minimalist design suitable for both formal suits and smart-casual outfits.',
 54.99, 'https://images.pexels.com/photos/1152077/pexels-photo-1152077.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 75, '30,32,34,36,38,40', 0),

(1, 'Tuxedo Dress Shirt', 'tuxedo-dress-shirt',
 'Formal tuxedo shirt with a pleated bib front and wingtip collar. Featuring hidden button placket and convertible French cuffs. Made from premium white broadcloth cotton.',
 74.99, 'https://images.pexels.com/photos/6626967/pexels-photo-6626967.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 55, 'S,M,L,XL,XXL', 0),

(1, 'Formal Cashmere Overcoat', 'cashmere-overcoat',
 'Luxurious charcoal cashmere-wool blend overcoat. Single-breasted with a notch collar, two side pockets, and inner chest pocket. Knee-length for warmth and sharp style.',
 399.99, 'https://images.pexels.com/photos/6764007/pexels-photo-6764007.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 15, 'S,M,L,XL', 1),

(1, 'Silk Necktie Collection', 'silk-necktie-collection',
 'Premium hand-woven silk necktie in classic solid navy. Width: 8cm. Features a keeper loop and tipping on the back blade. Pairs beautifully with white and light-colored shirts. Gift-boxed.',
 44.99, 'https://images.pexels.com/photos/2254115/pexels-photo-2254115.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 70, 'One Size', 0),

(1, 'Tan Suede Loafers', 'tan-suede-loafers',
 'Refined tan suede penny loafers with a Blake-stitched leather sole. Unlined construction for a lightweight, flexible fit. Perfect for garden parties and summer weddings.',
 139.99, 'https://images.pexels.com/photos/1464625/pexels-photo-1464625.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 30, '7,8,9,10,11,12', 0);

-- =============================================
-- WOMEN'S FORMAL WEAR (category_id = 2) — 20 Products
-- =============================================
INSERT INTO products (category_id, name, slug, description, price, image_url, stock, sizes, featured) VALUES
(2, 'Elegant Evening Gown', 'elegant-evening-gown',
 'Floor-length silk gown in emerald green. Features a sweetheart neckline, fitted bodice, and flowing A-line skirt. Adorned with delicate hand-sewn beading along the waistline.',
 350.00, 'https://images.pexels.com/photos/985635/pexels-photo-985635.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 20, 'XS,S,M,L,XL', 1),

(2, 'Cocktail Party Dress', 'cocktail-party-dress',
 'Chic knee-length black dress with intricate lace detailing. Features a flattering V-neckline, three-quarter sleeves, and a concealed back zipper. Crafted from premium stretch fabric.',
 180.00, 'https://images.pexels.com/photos/1536619/pexels-photo-1536619.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 40, 'XS,S,M,L,XL', 1),

(2, 'Diamond Clutch', 'diamond-clutch',
 'Sparkling silver clutch bag for evening wear. Encrusted with rhinestone crystals that catch the light beautifully. Features a magnetic snap closure and detachable chain strap.',
 89.99, 'https://images.pexels.com/photos/1152077/pexels-photo-1152077.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 15, 'One Size', 0),

(2, 'Red Satin Gown', 'red-satin-gown',
 'Stunning floor-length red satin gown with a high slit and halter neckline. Features a draped bodice, open back design, and sweep train. Bold and unforgettable for red carpet events.',
 389.99, 'https://images.pexels.com/photos/1755428/pexels-photo-1755428.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 18, 'XS,S,M,L,XL', 1),

(2, 'Black Silk Blouse', 'black-silk-blouse',
 '100% mulberry silk blouse in classic black. Features a V-neckline, long cuffed sleeves, and a relaxed yet polished silhouette. Versatile for office-to-evening transitions.',
 119.99, 'https://images.pexels.com/photos/1036623/pexels-photo-1036623.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 50, 'XS,S,M,L,XL', 0),

(2, 'Pearl Necklace Set', 'pearl-necklace-set',
 'Freshwater pearl necklace and matching stud earring set. Features lustrous AAA-grade pearls on a sterling silver chain with a lobster clasp. Classic elegance for weddings and galas.',
 129.99, 'https://images.pexels.com/photos/1191531/pexels-photo-1191531.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 35, 'One Size', 0),

(2, 'Formal Pencil Skirt', 'formal-pencil-skirt',
 'High-waisted black pencil skirt crafted from stretch wool blend. Knee-length with a back slit for ease of movement. Features a concealed zipper and satin waistband.',
 89.99, 'https://images.pexels.com/photos/1462637/pexels-photo-1462637.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 60, 'XS,S,M,L,XL', 0),

(2, 'Black Stiletto Heels', 'black-stiletto-heels',
 'Classic black patent leather stiletto pumps with a pointed toe. Heel height: 100mm with a cushioned insole for all-day comfort. The ultimate power shoe for any occasion.',
 149.99, 'https://images.pexels.com/photos/336372/pexels-photo-336372.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 45, '5,6,7,8,9,10', 0),

(2, 'Champagne Wrap Dress', 'champagne-wrap-dress',
 'Elegant champagne-gold wrap dress in flowing chiffon. Features flutter sleeves, a self-tie waist, and a midi-length hem. Universally flattering for weddings and garden parties.',
 199.99, 'https://images.pexels.com/photos/1055691/pexels-photo-1055691.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 30, 'XS,S,M,L,XL', 0),

(2, 'Sequin Mini Dress', 'sequin-mini-dress',
 'Show-stopping gold sequin mini dress with a bodycon fit. Features long sleeves, a crew neckline, and an invisible back zipper. Made to dazzle at celebrations and parties.',
 169.99, 'https://images.pexels.com/photos/2220316/pexels-photo-2220316.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 25, 'XS,S,M,L', 0),

(2, 'Women Formal Blazer', 'women-formal-blazer',
 'Tailored women''s blazer in classic black with a single-button closure. Features padded shoulders, front flap pockets, and a satin-lined interior. A chic power piece.',
 139.99, 'https://images.pexels.com/photos/1021693/pexels-photo-1021693.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 40, 'XS,S,M,L,XL', 0),

(2, 'Cashmere Evening Shawl', 'cashmere-evening-shawl',
 'Ultra-soft pashmina shawl in midnight black. Made from a cashmere-silk blend for luxurious drape and warmth. Generous size for versatile styling. The perfect cover-up for evening gowns.',
 79.99, 'https://images.pexels.com/photos/1374910/pexels-photo-1374910.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 55, 'One Size', 0),

(2, 'Gold Drop Earrings', 'gold-drop-earrings',
 '18K gold-plated drop earrings with cubic zirconia accents. Lightweight design with secure push-back closures. Length: 45mm. Hypoallergenic and nickel-free.',
 59.99, 'https://images.pexels.com/photos/1191536/pexels-photo-1191536.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 50, 'One Size', 0),

(2, 'Navy Velvet Dress', 'navy-velvet-dress',
 'Luxurious navy velvet midi dress with a sweetheart neckline and cap sleeves. Features a fitted bodice and gently flared skirt. Made from stretch velvet for a flattering fit.',
 219.99, 'https://images.pexels.com/photos/2065195/pexels-photo-2065195.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 22, 'XS,S,M,L,XL', 0),

(2, 'Formal Jumpsuit', 'formal-jumpsuit',
 'Sleek black wide-leg jumpsuit with a strapless sweetheart neckline. Features a fitted bodice with boning, a removable belt, and side pockets. A modern alternative to evening dresses.',
 229.99, 'https://images.pexels.com/photos/2235071/pexels-photo-2235071.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 28, 'XS,S,M,L,XL', 0),

(2, 'Crystal Hair Pin Set', 'crystal-hair-pins',
 'Set of 5 crystal-embellished hair pins in assorted floral designs. Made with hand-set rhinestones on gold-tone metal. Perfect for updos at weddings and proms. Comes in a velvet pouch.',
 34.99, 'https://images.pexels.com/photos/1395306/pexels-photo-1395306.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 65, 'One Size', 0),

(2, 'Blush Lace Midi Dress', 'blush-lace-midi-dress',
 'Romantic blush pink lace midi dress with a scalloped hem. Features a fitted bodice, cap sleeves, and a nude mesh lining. Intricate floral lace overlay for a stunning texture.',
 189.99, 'https://images.pexels.com/photos/2220318/pexels-photo-2220318.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 32, 'XS,S,M,L,XL', 0),

(2, 'Nude Satin Pumps', 'nude-satin-pumps',
 'Elegant nude satin pumps with a pointed toe and stiletto heel. Heel height: 85mm. Features a cushioned insole and non-slip sole. Pairs flawlessly with any color dress.',
 124.99, 'https://images.pexels.com/photos/1308324/pexels-photo-1308324.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 38, '5,6,7,8,9,10', 0),

(2, 'Beaded Evening Bag', 'beaded-evening-bag',
 'Artisan hand-beaded evening bag with intricate geometric patterns. Features a gold-tone metal frame, kiss-lock closure, and detachable chain strap. A statement piece for special nights.',
 109.99, 'https://images.pexels.com/photos/1204464/pexels-photo-1204464.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 20, 'One Size', 0),

(2, 'Ivory Formal Gown', 'ivory-formal-gown',
 'Ethereal ivory tulle gown with delicate floral appliqué. Features a plunging V-neckline, fitted bodice, and a voluminous layered skirt. Chapel-length train for a dramatic entrance.',
 429.99, 'https://images.pexels.com/photos/291759/pexels-photo-291759.jpeg?auto=compress&cs=tinysrgb&w=500&h=700&fit=crop', 12, 'XS,S,M,L,XL', 1);

-- =============================================
-- DEFAULT DATA
-- =============================================

-- Admin and test users
INSERT INTO users (username, email, password_hash, full_name, role) VALUES
('admin', 'admin@eleganza.com', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'Admin User', 'admin'),
('testuser', 'test@eleganza.com', 'ecd71870d1963316a97e3ac3408c9835ad8cf0f3c1bc703527c30265534f75ae', 'Test Customer', 'customer');

-- Coupons
INSERT INTO coupons (code, discount_percent, min_order, max_uses, active, expires_at) VALUES
('WELCOME10', 10, 50, 1000, 1, '2027-12-31'),
('ELEGANZA20', 20, 100, 500, 1, '2027-12-31'),
('VIP30', 30, 200, 100, 1, '2027-06-30'),
('FORMAL15', 15, 75, 800, 1, '2027-12-31'),
('NEWUSER25', 25, 150, 200, 1, '2027-12-31');

-- Sample reviews
INSERT INTO reviews (product_id, user_id, rating, comment) VALUES
(1, 2, 5, 'Absolutely stunning tuxedo! The fit is perfect and the satin lapels look incredible. Worth every penny.'),
(1, 2, 4, 'Great quality tuxedo. Arrived quickly and fits well. Would recommend for any formal event.'),
(2, 2, 5, 'Best suit I have ever owned. The Italian wool feels amazing and the tailoring is impeccable.'),
(4, 2, 4, 'Beautiful charcoal suit. Very versatile — I have worn it to 3 events already.'),
(7, 2, 5, 'These Oxfords are the real deal. Incredible craftsmanship and very comfortable.'),
(21, 2, 5, 'This gown made me feel like a princess! The beading detail is breathtaking.'),
(22, 2, 4, 'Perfect cocktail dress. The lace is beautiful and the fit is flattering.'),
(24, 2, 5, 'Absolutely gorgeous red gown. Turned heads at the gala!'),
(13, 2, 5, 'The double-breasted suit is a showstopper. Exceptional quality.'),
(40, 2, 5, 'Dream wedding dress material. The tulle and appliqué are stunning.');
