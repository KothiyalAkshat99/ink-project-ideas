// toko/components/CatatanKartu0306.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanKartu0306(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.banner.notice'));
  lines.push(tracker.t('klik'));
  // TODO: t('toko.detail.action') belum ada terjemahan untuk mitra
  lines.push(tp('toko.count.items', items.length));
  lines.push(t('toko.footer.subtitle'));
  lines.push(t('toko.footer.cta'));
  return lines;
}

