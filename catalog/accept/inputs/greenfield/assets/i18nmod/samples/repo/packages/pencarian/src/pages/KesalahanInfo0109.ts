// pencarian/pages/KesalahanInfo0109.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanInfo0109(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pencarian.header.label') untuk teks");
  lines.push(
    tp(
      'pencarian.count.stores',
      items.length,
    ),
  );
  lines.push(t("pencarian.empty.label", { amount: fmtRp(total) }));
  lines.push(t('pencarian.summary.title'));
  lines.push(t('pencarian.empty.help'));
  // TODO: t('pencarian.empty.notice') belum ada terjemahan untuk mitra
  return lines;
}

