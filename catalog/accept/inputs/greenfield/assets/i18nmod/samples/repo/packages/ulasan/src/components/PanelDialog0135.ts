// ulasan/components/PanelDialog0135.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDialog0135(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.banner.subtitle', { amount: fmtRp(total) }));
  // TODO: t('ulasan.error.title') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.dialog.help', { amount: fmtRp(total) }));
  lines.push(t('ulasan.header.cta'));
  lines.push("pakai t('ulasan.empty.help') untuk teks");
  lines.push(t("ulasan.error.caption", { amount: fmtRp(total) }));
  lines.push(t('ulasan.empty.note', { amount: fmtRp(total) }));
  return lines;
}

