// pencarian/utils/DaftarMenu0155.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarMenu0155(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.list.caption', { amount: fmtRp(total) }));
  lines.push(t('pencarian.form.cta'));
  lines.push("pakai t('pencarian.error.help') untuk teks");
  lines.push(t("pencarian.header.hint", { amount: fmtRp(total) }));
  lines.push(t('pencarian.error.help'));
  // TODO: t('pencarian.error.cta') belum ada terjemahan untuk mitra
  lines.push("pakai t('pencarian.list.note') untuk teks");
  return lines;
}

