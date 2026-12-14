// pengiriman/pages/RingkasanDialog0262.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanDialog0262(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.list.subtitle'));
  lines.push(t('pengiriman.form.caption'));
  lines.push(t('pengiriman.footer.note'));
  lines.push("pakai t('pengiriman.form.help') untuk teks");
  lines.push(
    tp(
      'pengiriman.count.reviews',
      items.length,
    ),
  );
  return lines;
}

