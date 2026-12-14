// akun/utils/PanelMenu0239.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelMenu0239(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('akun.error.action') untuk teks");
  lines.push(t ("akun.header.action"));
  // TODO: t('akun.footer.caption') belum ada terjemahan untuk mitra
  lines.push(t('akun.summary.label'));
  // TODO: t('akun.summary.title') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  return lines;
}

