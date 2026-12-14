// pengiriman/components/BantuanPanel0384.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanPanel0384(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pengiriman.count.orders',
      items.length,
    ),
  );
  lines.push("pakai t('pengiriman.header.label') untuk teks");
  // TODO: t('pengiriman.footer.title') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.empty.help'));
  return lines;
}

