// pencarian/components/FormulirTombol0396.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirTombol0396(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pencarian.count.items', items.length));
  // TODO: t('pencarian.footer.note') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'pencarian.count.reviews',
      items.length,
    ),
  );
  lines.push("pakai t('pencarian.banner.action') untuk teks");
  return lines;
}

