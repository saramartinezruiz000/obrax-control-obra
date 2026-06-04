const fs = require('fs');
const vm = require('vm');

const htmlPath = 'c:/Users/smart/OneDrive/Desktop/antigravity/software constructora/index.html';
const htmlContent = fs.readFileSync(htmlPath, 'utf8');

// Find all script blocks, capturing attributes and content separately
const scriptRegex = /<script\b([^>]*?)>([\s\S]*?)<\/script>/gi;
let match;
let scriptContent = '';

while ((match = scriptRegex.exec(htmlContent)) !== null) {
  const attrs = match[1];
  const body = match[2];
  if (!attrs.includes('src=')) {
    scriptContent += body + '\n';
  }
}

// Set up mock window and document environment
const mockLocalStorage = {
  store: {},
  getItem(key) { return this.store[key] || null; },
  setItem(key, val) { this.store[key] = String(val); },
  removeItem(key) { delete this.store[key]; },
  clear() { this.store = {}; }
};

const mockElements = {};
const mockDocument = {
  getElementById(id) {
    if (!mockElements[id]) {
      mockElements[id] = {
        id: id,
        classList: {
          add: (...classes) => {},
          remove: (...classes) => {},
          contains: (cls) => false,
        },
        style: {},
        setAttribute: (name, val) => {},
        innerHTML: '',
        value: '',
        addEventListener: (event, cb) => {},
        appendChild: (child) => {},
      };
    }
    return mockElements[id];
  },
  querySelectorAll(selector) { return []; },
  createElement(tag) {
    return {
      classList: { add: () => {}, remove: () => {} },
      style: {},
      innerHTML: '',
      setAttribute: () => {},
      appendChild: () => {},
    };
  }
};

const mockWindow = {
  localStorage: mockLocalStorage,
  document: mockDocument,
  console: console,
  setTimeout: setTimeout,
  clearTimeout: clearTimeout,
  setInterval: setInterval,
  clearInterval: clearInterval,
  addEventListener(event, cb) {
    if (event === 'DOMContentLoaded') {
      console.log('DOMContentLoaded listener registered.');
      setTimeout(() => {
        console.log('Executing DOMContentLoaded callback...');
        try {
          cb();
          console.log('DOMContentLoaded callback completed successfully!');
        } catch (err) {
          console.error('CRASH IN DOMContentLoaded:', err.stack || err);
        }
      }, 0);
    }
  },
  location: {
    reload: () => { console.log('Window reloaded'); }
  },
  lucide: {
    createIcons: () => {}
  },
  tailwind: {
    config: {}
  },
  Date: Date,
  Math: Math,
  JSON: JSON,
  Object: Object,
  Array: Array,
  String: String,
  Number: Number,
  Boolean: Boolean,
  RegExp: RegExp,
  parseFloat: parseFloat,
  parseInt: parseInt,
  isNaN: isNaN,
  encodeURIComponent: encodeURIComponent,
  decodeURIComponent: decodeURIComponent,
};
mockWindow.window = mockWindow;

// Create a context
const context = vm.createContext(mockWindow);

console.log('Running script in mock environment...');
try {
  vm.runInContext(scriptContent, context);
  console.log('Script loaded successfully. Waiting for DOMContentLoaded...');
  // Wait a short bit to let the DOMContentLoaded run
  setTimeout(() => {
    console.log('Finished testing.');
  }, 100);
} catch (err) {
  console.error('CRASH DETECTED DURING LOAD:');
  console.error(err.stack || err);
}
