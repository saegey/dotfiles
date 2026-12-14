// Helpers for setup-iphone that need macOS font and image APIs.
//   swift setup-iphone-render.swift fonts <family>
//       Prints "<face>\t<file path>" for each installed face of the family.
//   swift setup-iphone-render.swift icon <out.png> <text> <family> <face> <pixels> <columns> <#background> <#foreground>
//       Renders the text centred on a square, sized so <columns> characters fill about 76% of its width.
//       Pass the same columns for every icon so they share one font size.
import AppKit
import CoreText

func fail(_ message: String) -> Never {
    FileHandle.standardError.write((message + "\n").data(using: .utf8)!)
    exit(1)
}

func color(_ hex: String) -> NSColor {
    let digits = hex.trimmingCharacters(in: CharacterSet(charactersIn: "#"))
    guard digits.count == 6, let value = UInt32(digits, radix: 16) else { fail("Bad colour: \(hex)") }
    return NSColor(srgbRed: CGFloat((value >> 16) & 0xff) / 255, green: CGFloat((value >> 8) & 0xff) / 255,
                   blue: CGFloat(value & 0xff) / 255, alpha: 1)
}

func faces(_ family: String) -> [(String, String)] {
    let descriptor = NSFontDescriptor(fontAttributes: [.family: family])
    return descriptor.matchingFontDescriptors(withMandatoryKeys: [.family]).compactMap { match in
        guard let face = match.object(forKey: .face) as? String,
              let url = CTFontDescriptorCopyAttribute(match as CTFontDescriptor, kCTFontURLAttribute) as? URL
        else { return nil }
        return (face, url.path)
    }
}

func icon(out: String, text: String, family: String, face: String, pixels: Int, columns: Int,
          background: String, foreground: String) {
    guard let font = NSFont(descriptor: NSFontDescriptor(fontAttributes: [.family: family, .face: face]), size: 100),
          font.familyName == family
    else { fail("Font not installed: \(family) \(face)") }
    let side = CGFloat(pixels)
    let column = (String(repeating: "0", count: columns) as NSString).size(withAttributes: [.font: font]).width
    let size = 100 * side * 0.76 / column
    let attributes: [NSAttributedString.Key: Any] = [.font: font.withSize(size), .foregroundColor: color(foreground)]
    let line = CTLineCreateWithAttributedString(NSAttributedString(string: text, attributes: attributes))

    guard let bitmap = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: pixels, pixelsHigh: pixels,
                                        bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
                                        colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)
    else { fail("Could not create bitmap") }
    NSGraphicsContext.saveGraphicsState()
    guard let context = NSGraphicsContext(bitmapImageRep: bitmap) else { fail("Could not create context") }
    NSGraphicsContext.current = context
    color(background).setFill()
    NSRect(x: 0, y: 0, width: side, height: side).fill()
    // Centre the inked glyphs (bounds relative to the baseline), not the line box.
    let ink = CTLineGetImageBounds(line, context.cgContext)
    context.cgContext.textPosition = CGPoint(x: (side - ink.width) / 2 - ink.minX, y: (side - ink.height) / 2 - ink.minY)
    CTLineDraw(line, context.cgContext)
    NSGraphicsContext.restoreGraphicsState()
    guard let png = bitmap.representation(using: .png, properties: [:]) else { fail("Could not encode PNG") }
    do { try png.write(to: URL(fileURLWithPath: out)) } catch { fail("Could not write \(out): \(error)") }
}

let args = CommandLine.arguments
switch args.count > 1 ? args[1] : "" {
case "fonts" where args.count == 3:
    for (face, path) in faces(args[2]) { print("\(face)\t\(path)") }
case "icon" where args.count == 10:
    guard let pixels = Int(args[6]), let columns = Int(args[7]) else { fail("Bad size or columns") }
    icon(out: args[2], text: args[3], family: args[4], face: args[5], pixels: pixels, columns: columns,
         background: args[8], foreground: args[9])
default:
    fail("usage: fonts <family> | icon <out.png> <text> <family> <face> <pixels> <columns> <#bg> <#fg>")
}
