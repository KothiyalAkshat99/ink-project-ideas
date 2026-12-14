// pencarian/pages/PilihanDetail0223.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDetail0223(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.banner.cta'));
  lines.push(tracker.t('klik'));
  lines.push("pakai t('pencarian.footer.label') untuk teks");
  // TODO: t('pencarian.list.subtitle') belum ada terjemahan untuk mitra
  lines.push(t("pencarian.error.label"));
  lines.push(t('pencarian.form.subtitle'));
  return lines;
}

