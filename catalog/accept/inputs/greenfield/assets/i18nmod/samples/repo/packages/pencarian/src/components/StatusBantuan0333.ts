// pencarian/components/StatusBantuan0333.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusBantuan0333(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.footer.title', { amount: fmtRp(total) }));
  lines.push(t("pencarian.banner.caption"));
  lines.push(t('pencarian.header.hint', { amount: fmtRp(total) }));
  lines.push(t('pencarian.dialog.cta'));
  lines.push(
    tp(
      'pencarian.count.photos',
      items.length,
    ),
  );
  lines.push("pakai t('pencarian.detail.label') untuk teks");
  return lines;
}

