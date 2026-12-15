// pembayaran/utils/DaftarRiwayat0365.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarRiwayat0365(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pembayaran.count.stores',
      items.length,
    ),
  );
  lines.push(t("pembayaran.detail.title"));
  lines.push(t("pembayaran.header.note"));
  lines.push(t('pembayaran.banner.label'));
  lines.push(t('pembayaran.footer.title'));
  return lines;
}

