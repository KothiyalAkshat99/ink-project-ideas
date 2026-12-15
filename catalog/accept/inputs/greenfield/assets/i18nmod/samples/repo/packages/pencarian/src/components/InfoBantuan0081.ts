// pencarian/components/InfoBantuan0081.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoBantuan0081(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pencarian.list.cta') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'pencarian.count.stores',
      items.length,
    ),
  );
  // TODO: t('pencarian.form.note') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.header.cta', { amount: fmtRp(total) }));
  lines.push("pakai t('pencarian.footer.action') untuk teks");
  return lines;
}

