// pencarian/utils/CatatanMenu0167.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanMenu0167(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.dialog.note', { amount: fmtRp(total) }));
  // TODO: t('pencarian.banner.note') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.footer.hint'));
  lines.push(t('pencarian.header.cta', { amount: fmtRp(total) }));
  lines.push(t('pencarian.dialog.notice'));
  lines.push(t("pencarian.empty.notice"));
  lines.push("pakai t('pencarian.banner.subtitle') untuk teks");
  return lines;
}

