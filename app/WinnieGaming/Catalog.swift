import Foundation

enum PartSlot: String, CaseIterable, Identifiable {
    case cpu
    case gpu
    case ram
    case ssd
    case psu
    case board
    case cooler
    case pcCase

    var id: String { rawValue }

    var title: String {
        switch self {
        case .cpu: "CPU"
        case .gpu: "Graphics"
        case .ram: "Memory"
        case .ssd: "Storage"
        case .psu: "Power"
        case .board: "Board"
        case .cooler: "Cooler"
        case .pcCase: "Case"
        }
    }
}

struct PartOption: Identifiable, Hashable {
    let id: String
    let name: String
    let price: Int
}

struct Preset: Identifiable, Hashable {
    let id: String
    let name: String
    let picks: [PartSlot: String]
}

struct Spec: Identifiable, Hashable {
    let label: String
    let value: String
    var id: String { label }
}

struct BenchBuild: Identifiable, Hashable {
    let id: String
    let role: String
    let name: String
    let point: String
    let story: String
    let specs: [Spec]
    let elsewhere: Int
    let estimate: Int
    let priceNote: String
    let includes: [String]
}

struct BenchStep: Identifiable, Hashable {
    let id: String
    let title: String
    let body: String
}

struct LedgerItem: Identifiable, Hashable {
    let id: String
    let title: String
    let body: String
    let note: String
}

enum Policy {
    static let assembly = "$30 and I put it together. Only in Woodbury, Cottage Grove, Minneapolis, and within 30 miles. I buy the parts after you pay. Or bring old working PC parts, or a working laptop."
    static let shipping = "You pay the shipping. The shipping company has to insure the package. I will not buy parts or ship anything until you have paid, shipping included."
    static let fault = "I am not at fault for any faulty parts. You cannot sue me."
    static let estimate = "Our estimate. Not final, it can vary. Before tax."
    static let local = "$30 and I put it together. Local only."
}

enum ContactPoint {
    static let slack = URL(string: "https://join.slack.com/t/winniegaming/shared_invite/zt-4j9ty8oc3-XITa1N3jTA5tm2P~62NuHg")!
    static let email = URL(string: "mailto:help@winniegaming.com")!
    static let message = URL(string: "sms:help@winniegaming.com")!
    static let emailAddress = "help@winniegaming.com"
}

enum Catalog {
    static let fanIncludes = [
        "Assembly and cable dress",
        "48-hour load test",
        "Fan curve set for the desk",
        "30-day tune window",
    ]

    static let checkedIncludes = [
        "Assembly and cable dress",
        "48-hour load test",
        "Checked so it works",
        "30-day tune window",
    ]

    static let builds: [BenchBuild] = [
        BenchBuild(
            id: "beast",
            role: "Play · the big one",
            name: "The Beast",
            point: "A Ryzen 7 7800X3D and a Radeon RX 9070 XT. The power supply is 850W Gold so the card is not borrowing from the rest of the machine.",
            story: "The Beast is the quote for a high-frame-rate machine. Storage lands between 1TB and 2TB depending on what you already have. The parts are separate from the $30 to put it together.",
            specs: [
                Spec(label: "Processor", value: "AMD Ryzen 7 7800X3D"),
                Spec(label: "Graphics", value: "AMD Radeon RX 9070 XT"),
                Spec(label: "Memory", value: "32GB DDR5-6000"),
                Spec(label: "Storage", value: "1 to 2TB NVMe SSD"),
                Spec(label: "Power", value: "850W Gold"),
            ],
            elsewhere: 2600,
            estimate: 1900,
            priceNote: Policy.local,
            includes: fanIncludes
        ),
        BenchBuild(
            id: "daily",
            role: "Play · everyday",
            name: "The Daily",
            point: "The smaller machine. A Ryzen 5 7600 and a Radeon RX 7600, with a 650W Gold supply and a 1TB SSD.",
            story: "The Daily is the everyday machine. The parts are separate from the $30 to put it together.",
            specs: [
                Spec(label: "Processor", value: "AMD Ryzen 5 7600"),
                Spec(label: "Graphics", value: "AMD Radeon RX 7600"),
                Spec(label: "Memory", value: "32GB DDR5-6000"),
                Spec(label: "Storage", value: "1TB NVMe SSD"),
                Spec(label: "Power", value: "650W Gold"),
            ],
            elsewhere: 1400,
            estimate: 1050,
            priceNote: Policy.local,
            includes: fanIncludes
        ),
        BenchBuild(
            id: "works",
            role: "Play · the full list",
            name: "The Works",
            point: "A Ryzen 7 9800X3D and an RTX 5090 32GB in a Fractal North XL. The 360 radiator goes on top, which leaves 413 mm for the graphics card. A 304 mm 5090 fits.",
            story: "The 360 goes on top of a Fractal North XL. Fractal allows 413 mm for the graphics card with the radiator there, so a 304 mm 5090 Founders Edition fits, including room for the power cable. A card longer than 413 mm does not. The regular North is not the case. Same 48GB of RAM and 4TB SSD. Everywhere else this lands near $9,800. The cheapest path we found is about $8,400, mostly because a 32GB RTX 5090 was still about $6,500 when it was actually in stock.",
            specs: [
                Spec(label: "Processor", value: "AMD Ryzen 7 9800X3D"),
                Spec(label: "Graphics", value: "NVIDIA GeForce RTX 5090 32GB"),
                Spec(label: "Memory", value: "2 x 24GB DDR5-6000 (48GB)"),
                Spec(label: "Storage", value: "4TB NVMe"),
                Spec(label: "Board", value: "ROG Strix X870E-E WiFi"),
                Spec(label: "Power", value: "1200W ATX 3.1"),
                Spec(label: "Cooler", value: "Arctic Liquid Freezer III Pro 360"),
                Spec(label: "Case", value: "Fractal Design North XL. 360 radiator on top. GPU room is 413 mm."),
            ],
            elsewhere: 9800,
            estimate: 8400,
            priceNote: Policy.local,
            includes: fanIncludes
        ),
        BenchBuild(
            id: "starter",
            role: "Play · the start",
            name: "The Starter Kit",
            point: "A Ryzen 5 5600 and an RX 6600 8GB on a B550 mATX board, with 16GB of DDR4 and a 500GB SSD.",
            story: "The Starter Kit is the small AM4 machine. About $450 our way, about $575 everywhere else. Not final. It can vary.",
            specs: [
                Spec(label: "Processor", value: "AMD Ryzen 5 5600"),
                Spec(label: "Graphics", value: "AMD Radeon RX 6600 8GB"),
                Spec(label: "Board", value: "B550 mATX"),
                Spec(label: "Memory", value: "16GB DDR4-3200"),
                Spec(label: "Storage", value: "500GB NVMe"),
                Spec(label: "Power", value: "500W"),
                Spec(label: "Case", value: "mATX"),
            ],
            elsewhere: 575,
            estimate: 450,
            priceNote: Policy.local,
            includes: checkedIncludes
        ),
        BenchBuild(
            id: "job",
            role: "Play · practical",
            name: "Gets the Job Done",
            point: "A Ryzen 5 5600 and an Intel Arc B570 10GB on a Gigabyte B550M K, with 16GB of DDR4, a Kingston NV3 1TB, and a 750W Gold supply.",
            story: "Gets the Job Done is the practical AM4 machine. The Arc B570 has been moving between about $260 and $490. Our estimate is about $800. Everywhere else is about $1,150. Not final.",
            specs: [
                Spec(label: "Processor", value: "AMD Ryzen 5 5600"),
                Spec(label: "Graphics", value: "Intel Arc B570 10GB"),
                Spec(label: "Board", value: "GIGABYTE B550M K"),
                Spec(label: "Memory", value: "16GB DDR4-3200"),
                Spec(label: "Storage", value: "Kingston NV3 1TB"),
                Spec(label: "Power", value: "750W Gold"),
            ],
            elsewhere: 1150,
            estimate: 800,
            priceNote: Policy.local,
            includes: checkedIncludes
        ),
        BenchBuild(
            id: "scout",
            role: "Parts so far",
            name: "The Boy Scout",
            point: "Two parts so far. A Ryzen 5 5600 from a Newegg listing, and an ADATA Legend 710 1TB. The rest of the machine is still open.",
            story: "The Boy Scout is not a full PC yet. The Ryzen 5 5600 was $136.99 on a Newegg listing. The ADATA Legend 710 1TB was about $148 at Amazon and $150 at Newegg and Best Buy.",
            specs: [
                Spec(label: "Processor", value: "AMD Ryzen 5 5600, $136.99 at Newegg"),
                Spec(label: "Storage", value: "ADATA Legend 710 1TB"),
            ],
            elsewhere: 287,
            estimate: 285,
            priceNote: "CPU and SSD only. \(Policy.local)",
            includes: []
        ),
    ]

    static func build(_ id: String) -> BenchBuild? {
        builds.first { $0.id == id }
    }

    static let parts: [PartSlot: [PartOption]] = [
        .cpu: [
            PartOption(id: "5600", name: "Ryzen 5 5600", price: 137),
            PartOption(id: "7600", name: "Ryzen 5 7600", price: 180),
            PartOption(id: "7800", name: "Ryzen 7 7800X3D", price: 330),
            PartOption(id: "9800", name: "Ryzen 7 9800X3D", price: 370),
        ],
        .gpu: [
            PartOption(id: "6600", name: "RX 6600 8GB", price: 155),
            PartOption(id: "b570", name: "Intel Arc B570 10GB", price: 260),
            PartOption(id: "7600", name: "Radeon RX 7600", price: 390),
            PartOption(id: "9070", name: "Radeon RX 9070 XT", price: 850),
            PartOption(id: "5090", name: "RTX 5090 32GB", price: 6500),
        ],
        .ram: [
            PartOption(id: "16d4", name: "16GB DDR4-3200", price: 35),
            PartOption(id: "32", name: "32GB DDR5-6000", price: 95),
            PartOption(id: "48", name: "48GB DDR5-6000", price: 250),
        ],
        .ssd: [
            PartOption(id: "500", name: "500GB NVMe", price: 30),
            PartOption(id: "nv3", name: "Kingston NV3 1TB", price: 155),
            PartOption(id: "legend", name: "ADATA Legend 710 1TB", price: 148),
            PartOption(id: "1", name: "1TB NVMe", price: 70),
            PartOption(id: "2", name: "2TB NVMe", price: 150),
            PartOption(id: "4", name: "4TB NVMe", price: 430),
        ],
        .psu: [
            PartOption(id: "500", name: "500W", price: 40),
            PartOption(id: "750", name: "750W Gold", price: 55),
            PartOption(id: "650", name: "650W Gold", price: 90),
            PartOption(id: "850", name: "850W Gold", price: 130),
            PartOption(id: "1200", name: "1200W ATX 3.1", price: 220),
        ],
        .board: [
            PartOption(id: "b550k", name: "Gigabyte B550M K", price: 75),
            PartOption(id: "b550", name: "B550 mATX", price: 70),
            PartOption(id: "basic", name: "Basic AM5 board", price: 140),
            PartOption(id: "strix", name: "ROG Strix X870E-E WiFi", price: 400),
        ],
        .cooler: [
            PartOption(id: "stock", name: "Stock cooler", price: 0),
            PartOption(id: "air", name: "Air cooler", price: 40),
            PartOption(id: "arctic", name: "Arctic Liquid Freezer III Pro 360", price: 90),
        ],
        .pcCase: [
            PartOption(id: "matx", name: "mATX case", price: 35),
            PartOption(id: "mesh", name: "Simple mesh case", price: 80),
            PartOption(id: "north", name: "Fractal Design North", price: 140),
            PartOption(id: "northxl", name: "Fractal North XL", price: 140),
        ],
    ]

    static func options(for slot: PartSlot) -> [PartOption] {
        parts[slot] ?? []
    }

    static let presets: [Preset] = [
        Preset(id: "starter", name: "The Starter Kit", picks: [
            .cpu: "5600", .gpu: "6600", .ram: "16d4", .ssd: "500", .psu: "500", .board: "b550", .cooler: "stock", .pcCase: "matx",
        ]),
        Preset(id: "job", name: "Gets the Job Done", picks: [
            .cpu: "5600", .gpu: "b570", .ram: "16d4", .ssd: "nv3", .psu: "750", .board: "b550k", .cooler: "stock", .pcCase: "matx",
        ]),
        Preset(id: "scout", name: "The Boy Scout", picks: [
            .cpu: "5600", .gpu: "6600", .ram: "16d4", .ssd: "legend", .psu: "500", .board: "b550", .cooler: "stock", .pcCase: "matx",
        ]),
        Preset(id: "daily", name: "The Daily", picks: [
            .cpu: "7600", .gpu: "7600", .ram: "32", .ssd: "1", .psu: "650", .board: "basic", .cooler: "air", .pcCase: "mesh",
        ]),
        Preset(id: "beast", name: "The Beast", picks: [
            .cpu: "7800", .gpu: "9070", .ram: "32", .ssd: "2", .psu: "850", .board: "basic", .cooler: "air", .pcCase: "mesh",
        ]),
        Preset(id: "works", name: "The Works", picks: [
            .cpu: "9800", .gpu: "5090", .ram: "48", .ssd: "4", .psu: "1200", .board: "strix", .cooler: "arctic", .pcCase: "northxl",
        ]),
    ]

    static let ruler: [(String, String)] = [
        ("Load test", "48 hours"),
        ("Idle noise", "At the desk"),
        ("Cables", "Photographed"),
        ("Tune window", "30 days"),
    ]

    static let steps: [BenchStep] = [
        BenchStep(id: "01", title: "Listen", body: "Tell me the games, the software, the room, and the noise you will not live with."),
        BenchStep(id: "02", title: "Spec", body: "$30 and I put it together and help. Only in Woodbury, Cottage Grove, Minneapolis, and within 30 miles. I buy the parts after you pay. Or old working parts, or a laptop."),
        BenchStep(id: "03", title: "Assemble", body: "Sleeved where it matters, tied where it does not, then run under a real load. Not a ten-minute demo."),
        BenchStep(id: "04", title: "Hand off", body: "You leave with thermals, a fan curve, and 30 days if the desk feels different from the bench."),
    ]

    static let ledger: [LedgerItem] = [
        LedgerItem(id: "cases", title: "Cases", body: "Fronts that breathe without a whistle.", note: "Lancool, Torrent, sandwich SFF."),
        LedgerItem(id: "cooling", title: "Cooling", body: "Air unless the workload or the volume says otherwise.", note: "Noctua, Thermalright, Arctic."),
        LedgerItem(id: "graphics", title: "Graphics", body: "The card that holds the frame rate you named.", note: "Not the one with the brighter box."),
        LedgerItem(id: "memory", title: "Memory", body: "Kits whose profiles have already posted on this bench.", note: "DDR5 at the speed the CPU likes."),
        LedgerItem(id: "power", title: "Power", body: "One family, sized with headroom.", note: "Seasonic. Not doubled for drama."),
        LedgerItem(id: "cables", title: "Cables", body: "Sleeved where your eye lands. Tied everywhere else.", note: "Photographed before the panel goes on."),
    ]
}
